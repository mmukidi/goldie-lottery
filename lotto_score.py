#!/usr/bin/env python3
"""Log picks before the draw, score them after, and write the running scorecard.

The pick log is append-only except for the explicit v2 migration, which
archives the original rows unchanged before replacing the active set. A game/draw
that already has any line is otherwise left untouched, and nothing is written at or after 10 PM ET on the draw date
(or once that draw's result is already on disk). Scores go to a separate file
so the logged numbers are never edited to match the outcome.

Prize amounts are published base prizes only. Power Play is an optional add-on
on top of the $2 Powerball line. Mega Millions' $5 ticket includes a per-play
multiplier, but that multiplier is not in the draw feed, so it is not applied.
"""
import csv
import datetime as dt
import json
import math
import os
import statistics
import tempfile
from collections import Counter

import lotto_data
from lotto_data import GAMES, load_draws, load_history, logging_closed, now_et

LOG_VERSION = "2"
PICK_FIELDS = ["game", "target_date", "strategy", "whites", "bonus", "generated_at", "version", "weights"]
SCORED_FIELDS = [
    "game", "target_date", "strategy", "whites", "bonus",
    "actual_whites", "actual_bonus", "white_matches", "special_match",
    "hit_whites", "missed_winners", "missed_special",
    "prize_tier", "base_prize", "scored_at",
]
Z_BAR = 2.5
MIGRATION_TARGETS = {
    ("megamillions", "2026-12-18"),
    ("powerball", "2026-12-19"),
}


def archive_picks_path(data_dir):
    return os.path.join(data_dir, "picks_legacy_archive.csv")


def archive_scored_path(data_dir):
    return os.path.join(data_dir, "picks_legacy_archive_scored.csv")


# (white matches, special-ball hit) -> (tier name, base dollars). None means jackpot,
# which has no fixed base amount and is not added into the dollar total.
_PB_PRIZES = {
    (5, True): ("jackpot", None), (5, False): ("5", 1_000_000),
    (4, True): ("4+PB", 50_000), (4, False): ("4", 100),
    (3, True): ("3+PB", 100), (3, False): ("3", 7),
    (2, True): ("2+PB", 7), (2, False): ("none", 0),
    (1, True): ("1+PB", 4), (1, False): ("none", 0),
    (0, True): ("0+PB", 4), (0, False): ("none", 0),
}
# Mega Millions base matrix from the 2025-04-08 drawing ($5 ticket).
_MM_PRIZES = {
    (5, True): ("jackpot", None), (5, False): ("5", 1_000_000),
    (4, True): ("4+MB", 10_000), (4, False): ("4", 500),
    (3, True): ("3+MB", 200), (3, False): ("3", 10),
    (2, True): ("2+MB", 10), (2, False): ("none", 0),
    (1, True): ("1+MB", 7), (1, False): ("none", 0),
    (0, True): ("0+MB", 5), (0, False): ("none", 0),
}
# Previous $2 Mega Millions matrix (Mega Ball 1-25), through 2025-04-04.
_MM_PRIZES_OLD = {
    (5, True): ("jackpot", None), (5, False): ("5", 1_000_000),
    (4, True): ("4+MB", 10_000), (4, False): ("4", 500),
    (3, True): ("3+MB", 200), (3, False): ("3", 10),
    (2, True): ("2+MB", 10), (2, False): ("none", 0),
    (1, True): ("1+MB", 4), (1, False): ("none", 0),
    (0, True): ("0+MB", 2), (0, False): ("none", 0),
}


def picks_path(data_dir):
    return os.path.join(data_dir, "picks_log.csv")


def scored_path(data_dir):
    return os.path.join(data_dir, "picks_scored.csv")


def ticket_cost(game, when):
    if game == "megamillions" and when < GAMES["megamillions"]["matrix_start"]:
        return 2
    return GAMES[game]["ticket_cost"]


def prize_for(game, when, white_matches, special):
    """Return (tier, base_dollars). base_dollars is None for the jackpot."""
    table = _PB_PRIZES if game == "powerball" else (
        _MM_PRIZES_OLD if when < GAMES["megamillions"]["matrix_start"] else _MM_PRIZES)
    return table[(white_matches, bool(special))]


def white_mean_var(pool):
    """Expected white matches and variance for one 5-of-pool line. Mean is 25/pool."""
    mean = 5 * 5 / pool
    var = 5 * (5 / pool) * (1 - 5 / pool) * (pool - 5) / (pool - 1)
    return mean, var


def score_line(game, when, pick_whites, pick_bonus, actual_whites, actual_bonus):
    hits = sorted(set(pick_whites) & set(actual_whites))
    missed = sorted(set(actual_whites) - set(pick_whites))
    special = int(pick_bonus) == int(actual_bonus)
    tier, prize = prize_for(game, when, len(hits), special)
    return {
        "white_matches": len(hits),
        "special_match": int(special),
        "hit_whites": " ".join(str(n) for n in hits),
        "missed_winners": " ".join(str(n) for n in missed),
        "missed_special": 0 if special else 1,
        "prize_tier": tier,
        "base_prize": "" if prize is None else str(prize),
        "actual_whites": " ".join(str(n) for n in sorted(actual_whites)),
        "actual_bonus": str(int(actual_bonus)),
    }


def _read_dicts(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_picks(path):
    return _read_dicts(path)


def read_scored(path):
    return _read_dicts(path)


def _header_fields(path):
    with open(path, encoding="utf-8") as fh:
        line = fh.readline()
    return [part.strip() for part in line.strip().split(",")] if line else []


def _write_rows(path, fields, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fields})


def _append_rows(path, fields, rows):
    _ensure_trailing_newline(path)
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fields})


def _ensure_trailing_newline(path):
    with open(path, "rb") as fh:
        fh.seek(0, os.SEEK_END)
        if fh.tell() == 0:
            return
        fh.seek(-1, os.SEEK_END)
        if fh.read(1) == b"\n":
            return
    with open(path, "ab") as fh:
        fh.write(b"\n")


def _stamp(now):
    clock = lotto_data._as_et(now) if now is not None else now_et()
    if getattr(clock, "tzinfo", None):
        clock = clock.replace(tzinfo=None)
    return clock.isoformat(timespec="seconds")


def commit_pick_set(path, rows, now=None, actual_known=False):
    """Append one game's lines for one target draw, or leave the file unchanged.

    Returns (n_added, status) with status in {'added', 'exists', 'cutoff', 'empty'}.
    'exists' wins over 'cutoff': a draw that was logged on time is never rewritten,
    even if this function is called again after the draw.
    """
    if not rows:
        return 0, "empty"
    games = {row["game"] for row in rows}
    targets = {row["target_date"] for row in rows}
    if len(games) != 1 or len(targets) != 1:
        raise ValueError("a pick set is one game and one target draw")
    game = rows[0]["game"]
    target = dt.date.fromisoformat(rows[0]["target_date"])
    existing = read_picks(path) if os.path.exists(path) else []
    if any(row["game"] == game and row["target_date"] == target.isoformat() for row in existing):
        return 0, "exists"
    if actual_known or logging_closed(target, now):
        return 0, "cutoff"
    stamped = []
    for row in rows:
        item = {key: row.get(key, "") for key in PICK_FIELDS}
        item["version"] = item["version"] or LOG_VERSION
        item["generated_at"] = item["generated_at"] or _stamp(now)
        stamped.append(item)
    if any("size=" in r["weights"] for r in stamped):
        import lotto_feedback
        issues = lotto_feedback.validate_set(game, target, stamped)
        if issues:
            raise ValueError("Invalid pick set: " + ", ".join(issues))
    if not os.path.exists(path):
        _write_rows(path, PICK_FIELDS, stamped)
    elif _header_fields(path) != PICK_FIELDS:
        _write_rows(path, PICK_FIELDS, existing + stamped)
    else:
        _append_rows(path, PICK_FIELDS, stamped)
    return len(stamped), "added"


def draw_index(data_dir):
    found = {}
    for game in GAMES:
        for when, whites, bonus in load_history(game, data_dir):
            found.setdefault((game, when), (whites, bonus))
    return found


def score_pending(data_dir, now=None, *, archived=False):
    """Score logged lines whose draw is in the history and that are not scored yet.

    Returns the number of new score rows. Existing score rows are not rewritten.
    """
    log_file = archive_picks_path(data_dir) if archived else picks_path(data_dir)
    out_file = archive_scored_path(data_dir) if archived else scored_path(data_dir)
    picks = read_picks(log_file)
    already = read_scored(out_file)
    done = {(row["game"], row["target_date"], row["strategy"]) for row in already}
    index = draw_index(data_dir)
    fresh = []
    for row in picks:
        key = (row["game"], row["target_date"], row["strategy"])
        if key in done:
            continue
        when = dt.date.fromisoformat(row["target_date"])
        actual = index.get((row["game"], when))
        if actual is None:
            continue
        scored = score_line(
            row["game"], when,
            [int(n) for n in row["whites"].split()], int(row["bonus"]),
            actual[0], actual[1])
        fresh.append({
            "game": row["game"], "target_date": row["target_date"], "strategy": row["strategy"],
            "whites": row["whites"], "bonus": row["bonus"], "scored_at": _stamp(now), **scored,
        })
        done.add(key)
    if not fresh:
        return 0
    fresh.sort(key=lambda row: (row["target_date"], row["game"], row["strategy"]))
    if not os.path.exists(out_file):
        _write_rows(out_file, SCORED_FIELDS, fresh)
    elif _header_fields(out_file) != SCORED_FIELDS:
        _write_rows(out_file, SCORED_FIELDS, already + fresh)
    else:
        _append_rows(out_file, SCORED_FIELDS, fresh)
    return len(fresh)


def format_weights(name, tuned=None):
    import lotto_predictor as predictor

    def fmt(params):
        freq, due, hot, half = params
        half_txt = str(int(half)) if float(half).is_integer() else str(half)
        return f"{freq:.2f}/{due:.2f}/{hot:.2f}/h{half_txt}"

    if name == predictor.ADAPTIVE_NAME and tuned:
        whites, bonus = tuned["whites"], tuned["bonus"]
        return (f"w={fmt(whites['params'])};b={fmt(bonus['params'])};"
                f"adopted_w={int(whites['adopted'])};adopted_b={int(bonus['adopted'])}")
    if name == "Formula (frequency + due + hot)":
        return f"w={fmt(predictor.DEFAULT_PARAMS)};b={fmt(predictor.DEFAULT_PARAMS)}"
    return "fixed"


def migration_eligible(game, target, rows):
    """Only the two explicitly authorized pending v2 targets may migrate."""
    return ((game, str(target)) in MIGRATION_TARGETS and bool(rows)
            and all(r.get("version") == "2" for r in rows))


def migrate_pick_set(data_dir, game, target, new_rows, now, actual_known=False):
    """Archive the v2 set before replacing it with one validated v3 set.

    The separate archive is excluded from the active log, scorecard and budget.
    An interrupted archive write can be retried without adding duplicate rows.
    """
    import lotto_feedback
    import lotto_plan
    path = picks_path(data_dir)
    key = (game, str(target))
    existing = read_picks(path)
    old = [r for r in existing if (r["game"], r["target_date"]) == key]
    if not migration_eligible(game, target, old):
        return 0, "exists"
    if actual_known or logging_closed(target, now):
        return 0, "cutoff"
    if any((r["game"], r["target_date"]) == key for r in read_scored(scored_path(data_dir))):
        return 0, "already scored"
    if lotto_feedback.validate_set(game, target, old):
        raise ValueError("Invalid legacy set; migration stopped")
    if not new_rows or any((r["game"], r["target_date"]) != key or
                           r.get("version") != lotto_plan.VERSION for r in new_rows):
        raise ValueError("Migration requires a new v3 set for the same draw")
    archive_path = archive_picks_path(data_dir)
    archived = read_picks(archive_path)
    prior = [r for r in archived if (r["game"], r["target_date"]) == key]
    if prior and prior != old:
        raise ValueError("Archived legacy rows differ; migration stopped")
    with tempfile.TemporaryDirectory(dir=data_dir) as tmp:
        staged = os.path.join(tmp, "picks.csv")
        _write_rows(staged, PICK_FIELDS, [r for r in existing if (r["game"], r["target_date"]) != key])
        added, status = commit_pick_set(staged, new_rows, now=now, actual_known=actual_known)
        if status != "added":
            return added, status
        if not prior:
            archived_staged = os.path.join(tmp, "archive.csv")
            _write_rows(archived_staged, PICK_FIELDS, archived + old)
            os.replace(archived_staged, archive_path)
        os.replace(staged, path)
    return added, "migrated"


def log_next_draws(data_dir, games, now=None, days=365, learn=True, learn_window=60):
    """Log the next draw for each game, if the cutoff is still open and nothing is logged.

    Returns (messages, tuner_notes). tuner_notes only includes games whose tuner ran
    while building this set, so the scorecard can reuse that result.
    """
    import lotto_predictor as predictor

    live = now is None
    now = now_et() if now is None else now
    start = predictor.default_start(now)
    messages, notes = [], {}
    log_file = picks_path(data_dir)
    for game in games:
        cfg = GAMES[game]
        target = predictor.next_draw_date(game, start)
        draws = load_draws(game, data_dir)
        known = any(when == target for when, _, _ in draws)
        existing = read_picks(log_file)
        saved = [row for row in existing if row["game"] == game and row["target_date"] == target.isoformat()]
        migrate = migration_eligible(game, target, saved)
        if saved and not migrate:
            messages.append(f"[{cfg['label']}] picks for {target.isoformat()} already logged; left unchanged")
            continue
        if known or logging_closed(target, now):
            messages.append(
                f"[{cfg['label']}] not logging {target.isoformat()}: sales cutoff has passed or the draw is already stored")
            continue
        import lotto_plan
        try:
            rows, tuned = lotto_plan.build(game, target, draws, existing, days, learn, learn_window)
        except ValueError as error:
            messages.append(f"[{cfg['label']}] {error}")
            continue
        if tuned:
            notes[game] = predictor.learn_note(tuned)
        stamp = now_et() if live else now
        if migrate:
            added, status = migrate_pick_set(data_dir, game, target, rows, stamp, actual_known=known)
        else:
            added, status = commit_pick_set(log_file, rows, now=stamp, actual_known=known)
        messages.append(f"[{cfg['label']}] logged {added} line(s) for {target.isoformat()} ({status})")
    return messages, notes


def signals_before(draws, game, target, days=365):
    """Frequency signals from draws strictly before `target` (no leakage of that draw)."""
    import lotto_predictor as predictor

    cfg = GAMES[game]
    history, start = predictor.history_for(draws, target, days, cfg)
    whites = [nums for nums, _ in history]
    counts = Counter(n for nums in whites for n in nums)
    out = {"history": history, "counts": counts, "start": start,
           "z_freq": {}, "z_due": {}, "z_hot": {}, "scores": {}}
    if whites:
        z_freq, z_due, z_hot = predictor.score_components(whites, cfg["whites"])
        out.update(z_freq=z_freq, z_due=z_due, z_hot=z_hot,
                   scores=predictor.score_pool(whites, cfg["whites"]))
    return out


def classify_number(number, signals, pool):
    """Descriptive bucket for the scorecard. Not an input to the picker."""
    z_freq = signals["z_freq"].get(number, 0.0)
    z_due = signals["z_due"].get(number, 0.0)
    z_hot = signals["z_hot"].get(number, 0.0)
    hot, overdue = z_hot >= 0.75, z_due >= 0.75
    if hot and overdue:
        bucket = "hot and overdue"
    elif hot:
        bucket = "hot"
    elif overdue:
        bucket = "overdue"
    elif abs(z_freq) < 0.5:
        bucket = "mid-frequency"
    elif z_freq >= 0.5:
        bucket = "frequent"
    else:
        bucket = "cold"
    scores = signals["scores"]
    if scores:
        order = sorted(scores, key=scores.get, reverse=True)
        rank = order.index(number) + 1 if number in order else None
    else:
        rank = None
    return {
        "number": number, "bucket": bucket,
        "half": "low" if number <= pool // 2 else "high",
        "decade": f"{((number - 1) // 10) * 10}s",
        "z_freq": round(z_freq, 2), "z_due": round(z_due, 2), "z_hot": round(z_hot, 2),
        "formula_rank": rank, "pool": pool,
    }


def _dollars(row):
    raw = row.get("base_prize", "")
    if raw in ("", None):
        return None
    return int(raw)


def _strategy_order():
    import lotto_predictor as predictor
    return list(predictor.ALL_NAMES)


def _summary_stats(rows, pool, bonus_pool):
    import lotto_research
    whites = [int(row["white_matches"]) for row in rows]
    specials = [int(row["special_match"]) for row in rows]
    mean, var = white_mean_var(pool)
    n = len(rows)
    se = math.sqrt(var / n)
    avg = statistics.mean(whites)
    z_white = (avg - mean) / se if se else 0.0
    p = 1 / bonus_pool
    rate = statistics.mean(specials)
    se_s = math.sqrt(p * (1 - p) / n)
    z_special = (rate - p) / se_s if se_s else 0.0
    prize = sum(value for value in (_dollars(row) for row in rows) if value is not None)
    jackpots = sum(1 for row in rows if row["prize_tier"] == "jackpot")
    cost = 0
    for row in rows:
        cost += ticket_cost(row["game"], dt.date.fromisoformat(row["target_date"]))
    best = max(rows, key=lambda row: (int(row["white_matches"]), int(row["special_match"]), _dollars(row) or 0))
    return {
        "draws": n,
        "avg_whites": round(avg, 4),
        "random_whites": round(mean, 4),
        "z_whites": round(z_white, 4),
        "ci_whites": lotto_research.chance_band(pool, n),
        "special_hits": int(sum(specials)),
        "special_rate": round(rate, 4),
        "random_special": round(p, 4),
        "z_special": round(z_special, 4),
        "ci_special": lotto_research.binomial_interval(sum(specials), n),
        "prize_dollars": prize,
        "jackpots": jackpots,
        "cost_dollars": cost,
        "best": {
            "date": best["target_date"],
            "whites": int(best["white_matches"]),
            "special": int(best["special_match"]),
            "tier": best["prize_tier"],
            "prize": _dollars(best),
        },
    }


def _fmt_best(best):
    special = "special hit" if best["special"] else "special miss"
    if best["tier"] == "jackpot":
        money = "jackpot (no fixed base prize)"
    elif not best["prize"]:
        money = "$0"
    else:
        money = f"${best['prize']:,}"
    return f"{best['whites']} white(s), {special}, {money} on {best['date']}"


def _fmt_z(z):
    return f"{z:+.2f}"


def tuner_note(game, data_dir, days=365, window=60, now=None):
    import lotto_predictor as predictor

    draws = load_draws(game, data_dir)
    cfg = GAMES[game]
    target = predictor.next_draw_date(game, predictor.default_start(now))
    if sum(1 for when, _, _ in draws if when < target) < 40:
        return "not enough history before the next draw to run the adaptive tuner"
    tuned = predictor.tune(draws, cfg, target, days, window)
    return predictor.learn_note(tuned)


def build_scorecard(data_dir, tuner_notes=None, include_tuner=True, now=None):
    picks = read_picks(picks_path(data_dir))
    scored = read_scored(scored_path(data_dir))
    done = {(row["game"], row["target_date"], row["strategy"]) for row in scored}
    order = _strategy_order()
    rank = {name: i for i, name in enumerate(order)}
    strategies = []
    for game, cfg in GAMES.items():
        names = []
        for row in scored:
            if row["game"] == game and row["strategy"] not in names:
                names.append(row["strategy"])
        names.sort(key=lambda name: (rank.get(name, 100), name))
        for name in names:
            rows = [row for row in scored if row["game"] == game and row["strategy"] == name]
            stats = _summary_stats(rows, cfg["whites"], cfg["bonus"])
            stats["game"] = game
            stats["strategy"] = name
            strategies.append(stats)
    missed = []
    for game, cfg in GAMES.items():
        rows = [row for row in scored if row["game"] == game]
        if not rows:
            continue
        target_text = max(row["target_date"] for row in rows)
        block = [row for row in rows if row["target_date"] == target_text]
        target = dt.date.fromisoformat(target_text)
        actual_whites = [int(n) for n in block[0]["actual_whites"].split()]
        actual_bonus = int(block[0]["actual_bonus"])
        picked = set()
        specials = set()
        for row in block:
            picked.update(int(n) for n in row["whites"].split())
            specials.add(int(row["bonus"]))
        signals = signals_before(load_draws(game, data_dir), game, target)
        placed = []
        for number in actual_whites:
            info = classify_number(number, signals, cfg["whites"])
            info["picked_by_any"] = number in picked
            placed.append(info)
        special_info = {
            "number": actual_bonus,
            "picked_by_any": actual_bonus in specials,
        }
        top_key = max((int(row["white_matches"]), int(row["special_match"])) for row in block)
        closest = [row["strategy"] for row in block
                   if (int(row["white_matches"]), int(row["special_match"])) == top_key]
        closest.sort(key=lambda name: rank.get(name, 100))
        missed.append({
            "game": game,
            "date": target_text,
            "winning_whites": actual_whites,
            "winning_bonus": actual_bonus,
            "closest": closest,
            "closest_whites": top_key[0],
            "closest_special": top_key[1],
            "unpicked_whites": [n for n in actual_whites if n not in picked],
            "special_unpicked": actual_bonus not in specials,
            "placements": placed,
            "special": special_info,
        })
    pending = [row for row in picks if (row["game"], row["target_date"], row["strategy"]) not in done]
    notes = dict(tuner_notes or {})
    if include_tuner:
        for game in GAMES:
            if game not in notes:
                try:
                    notes[game] = tuner_note(game, data_dir, now=now)
                except Exception as exc:
                    notes[game] = f"adaptive tuner did not run ({type(exc).__name__}: {exc})"
    data_status = []
    for game, cfg in GAMES.items():
        draws = load_draws(game, data_dir)
        latest = draws[0][0] if draws else None
        expected, behind = lotto_data.staleness(game, latest, now)
        data_status.append({
            "game": game, "label": cfg["label"],
            "latest": latest.isoformat() if latest else None,
            "expected": expected.isoformat(),
            "behind_days": behind,
        })
    import lotto_predictor as predictor
    import lotto_closeness
    closeness = {}
    for game, cfg in GAMES.items():
        mine = [row for row in scored if row["game"] == game
                and (game != "megamillions" or row["target_date"] >= cfg["matrix_start"].isoformat())]
        if mine:
            closeness[game] = lotto_closeness.leaderboard(mine, cfg["whites"], cfg["bonus"])
    zs = [abs(row["z_whites"]) for row in strategies] + [abs(row["z_special"]) for row in strategies]
    return {
        "data": data_status,
        "closeness": closeness,
        "strategies": strategies,
        "missed": missed,
        "pending": [{key: row.get(key, "") for key in ("game", "target_date", "strategy", "whites", "bonus")}
                    for row in pending],
        "tuner": notes,
        "max_abs_z": round(max(zs), 4) if zs else None,
        # Several z-scores are on the card, so the bar is corrected for how many there are.
        "z_bar": predictor.bonferroni_z(2*len(zs), floor=Z_BAR) if zs else Z_BAR,
        "z_tests": len(zs),
        "z_adopt": predictor.Z_ADOPT,
        "z_candidates": predictor.N_CANDIDATES,
        "prize_note": (
            "Base prizes only. Power Play is not part of the $2 Powerball line. "
            "The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. "
            "Jackpots have no fixed base amount and are counted separately from the dollar total."
        ),
    }


def _money(amount):
    return f"${amount:,}"


def render_markdown(card):
    lines = [
        "# Scorecard",
        "",
        f"Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= {card['z_bar']}**. That bar is corrected for the {card.get('z_tests', 0)} z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.",
        "",
        "White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.",
        "",
        card["prize_note"],
        "",
        "## Data",
        "",
    ]
    for row in card["data"]:
        if row["latest"] is None:
            lines.append(f"- **{row['label']}:** no current-matrix draws stored. Last expected draw {row['expected']}.")
        elif row["behind_days"]:
            lines.append(
                f"- **{row['label']}:** latest draw {row['latest']}, {row['behind_days']} day(s) behind the last expected draw {row['expected']}.")
        else:
            lines.append(
                f"- **{row['label']}:** latest draw {row['latest']}, current through the last expected draw {row['expected']}.")
    lines.extend(["", "## By strategy", ""])
    if not card["strategies"]:
        lines.append("No logged lines have been scored yet.")
    else:
        lines.append("| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |")
        lines.append("|---|---|---:|---|---|---|---|")
        labels = {game: cfg["label"] for game, cfg in GAMES.items()}
        for row in card["strategies"]:
            white = (f"{row['avg_whites']:.2f} vs {row['random_whites']:.2f}, "
                     f"z={_fmt_z(row['z_whites'])}, chance band {row['ci_whites'][0]:.2f} to {row['ci_whites'][1]:.2f}")
            special = (f"{row['special_hits']}/{row['draws']} ({100 * row['special_rate']:.1f}%) "
                       f"CI {row['ci_special'][0]:.1%}–{row['ci_special'][1]:.1%} vs {100 * row['random_special']:.1f}%, z={_fmt_z(row['z_special'])}")
            prize = _money(row["prize_dollars"])
            if row["jackpots"]:
                prize += f" + {row['jackpots']} jackpot"
            money = f"{prize} vs {_money(row['cost_dollars'])}"
            lines.append(
                f"| {labels[row['game']]} | {row['strategy']} | {row['draws']} | {white} | {special} | {money} | {_fmt_best(row['best'])} |")
        total_prize = sum(row["prize_dollars"] for row in card["strategies"])
        total_cost = sum(row["cost_dollars"] for row in card["strategies"])
        jackpots = sum(row["jackpots"] for row in card["strategies"])
        extra = f", plus {jackpots} jackpot hit(s) not given a dollar value" if jackpots else ""
        lines.extend(["",
                      f"Hypothetical cost of all experiments, including controls: **{_money(total_prize)}** in base prizes against **{_money(total_cost)}** in ticket cost{extra}."])
        if card["max_abs_z"] is not None and card["max_abs_z"] < card["z_bar"]:
            lines.append(
                f"The largest |z| on this card is **{card['max_abs_z']:.2f}**, under the {card['z_bar']} bar. That is what chance looks like on this sample.")
        elif card["max_abs_z"] is not None:
            lines.append(
                f"The largest |z| on this card is **{card['max_abs_z']:.2f}**. Read it against the sample size above before treating it as a pattern. The adaptive tuner does not train on these logged lines.")
    lines.extend(["", "## Closest strategies", ""])
    lines.append("Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) "
                 "and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades "
                 "of the winning numbers. Only the number part can show a strategy beating luck; shape points "
                 "come from building typical-looking lines, which every Goldie strategy does.")
    labels = {game: cfg["label"] for game, cfg in GAMES.items()}
    for game, board in (card.get("closeness") or {}).items():
        lines.extend(["", f"### {labels[game]}", "",
                      f"Random line: numbers {board['chance_numbers']}, shape {board['chance_shape']} "
                      f"for a random line of typical shape (total {board['chance_mean']}).", "",
                      "| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |",
                      "|---:|---|---:|---:|---:|---:|---:|---|---|"])
        for i, row in enumerate(board["rows"], 1):
            verdict = "fits chance" if abs(row["z"]) < card["z_bar"] else ("above chance" if row["z"] > 0 else "below chance")
            lines.append(f"| {i} | {row['strategy']} | {row['draws']} | {row['avg']} | {row['numbers']} | {row['shape']} | "
                         f"{row['recent_avg']} | {row['best']} on {row['best_date']} ({row['best_line']}) | {verdict} (z {row['z']:+.2f}) |")
    lines.extend(["", "## What we missed", ""])
    if not card["missed"]:
        lines.append("No scored draw yet, so there is nothing to compare.")
    for block in card["missed"]:
        label = GAMES[block["game"]]["label"]
        bonus_name = GAMES[block["game"]]["bonus_name"]
        whites = " ".join(f"{n:02d}" for n in block["winning_whites"])
        lines.append(f"### {label} {block['date']}")
        lines.append("")
        lines.append(f"Winning numbers: **{whites}** + {bonus_name} **{block['winning_bonus']:02d}**.")
        if len(block["closest"]) == 1:
            who = block["closest"][0]
            lines.append(
                f"Closest logged line: **{who}** with {block['closest_whites']} white hit(s)"
                f" and a special-ball {'hit' if block['closest_special'] else 'miss'}.")
        else:
            joined = ", ".join(block["closest"])
            lines.append(
                f"Closest logged lines tied at {block['closest_whites']} white hit(s)"
                f" and a special-ball {'hit' if block['closest_special'] else 'miss'}: {joined}.")
        if block["unpicked_whites"]:
            missed_txt = " ".join(f"{n:02d}" for n in block["unpicked_whites"])
            lines.append(f"Winning white balls no logged strategy picked: **{missed_txt}**.")
        else:
            lines.append("Every winning white ball was on at least one logged line.")
        if block["special_unpicked"]:
            lines.append(f"No logged line had {bonus_name} {block['winning_bonus']:02d}.")
        else:
            lines.append(f"At least one logged line had {bonus_name} {block['winning_bonus']:02d}.")
        lines.append("")
        lines.append("Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.")
        lines.append("")
        lines.append("| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |")
        lines.append("|---:|---|---|---|---:|---:|---:|---:|---|")
        for info in block["placements"]:
            rank_txt = "" if info["formula_rank"] is None else str(info["formula_rank"])
            lines.append(
                f"| {info['number']:02d} | {info['bucket']} | {info['half']} | {info['decade']} | {rank_txt} | "
                f"{info['z_freq']:+.2f} | {info['z_due']:+.2f} | {info['z_hot']:+.2f} | "
                f"{'yes' if info['picked_by_any'] else 'no'} |")
        lines.append("")
    lines.extend(["## What to try next time", ""])
    lines.append(
        f"Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= {card.get('z_adopt', Z_BAR)}** (corrected for the {card.get('z_candidates', 0)} settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.")
    lines.append("")
    if not card["tuner"]:
        lines.append("The adaptive tuner was not run for this copy of the report.")
    else:
        for game, cfg in GAMES.items():
            note = card["tuner"].get(game)
            if note:
                lines.append(f"- **{cfg['label']}:** {note}")
    if card["missed"]:
        lines.append("")
        lines.append(
            f"On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= {card.get('z_adopt', Z_BAR)} bar on the walk-forward tuner before any weight moved.")
    lines.extend(["", "## Waiting on a draw", ""])
    if not card["pending"]:
        lines.append("No logged lines are waiting on a result.")
    else:
        lines.append("| Game | Draw | Strategy | Whites | Special |")
        lines.append("|---|---|---|---|---:|")
        for row in card["pending"]:
            lines.append(
                f"| {GAMES[row['game']]['label']} | {row['target_date']} | {row['strategy']} | {row['whites']} | {row['bonus']} |")
    lines.append("")
    return "\n".join(lines)


def write_reports(data_dir, report_dir, tuner_notes=None, include_tuner=True, now=None):
    card = build_scorecard(data_dir, tuner_notes=tuner_notes, include_tuner=include_tuner, now=now)
    os.makedirs(report_dir, exist_ok=True)
    md_path = os.path.join(report_dir, "scorecard.md")
    json_path = os.path.join(report_dir, "scorecard.json")
    text = render_markdown(card)
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(card, fh, indent=2)
        fh.write("\n")
    return md_path, json_path

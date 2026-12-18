"""Reconcile published outcomes and evaluate pre-draw candidates on paired draws."""
import datetime as dt
import math
from collections import defaultdict
from pathlib import Path

import lotto_data as data
import lotto_predictor as model
import lotto_score as score

BLOCK = 100
START = dt.date(2026, 12, 18)
FIELDS = ["game", "target_date", "result", "suggestions", "scored", "status", "issues", "decision"]


def groups(rows, game):
    out = defaultdict(list)
    for row in rows:
        if row["game"] == game:
            out[row["target_date"]].append(row)
    return out


def expected_dates(game, last):
    import lotto_plan
    while last >= data.GAMES[game]["matrix_start"]:
        yield last
        last = lotto_plan.predecessor(game, last)


def line(row):
    whites = row["whites"]
    return sorted(map(int, whites.split() if isinstance(whites, str) else whites)), int(row["bonus"])


def validate_set(game, day, rows, simulation=False):
    """Legacy rows are checked for integrity, but cannot be used for promotion."""
    import lotto_plan as plan
    issues = []
    names = {r["strategy"] for r in rows}
    if len(names) != len(rows):
        issues.append("duplicate strategy")
    for row in rows:
        if not data.validate_draw(game, day, *line(row))[0]:
            issues.append("invalid ticket")
        if not simulation:
            stamp = row.get("generated_at")
            if not stamp or data.logging_closed(day, dt.datetime.fromisoformat(stamp)):
                issues.append("missing or late timestamp")
    if not any(str(r.get("version")) == plan.VERSION for r in rows):
        return issues
    tags = [plan.metadata(r) for r in rows]
    meta = tags[0]
    if any(str(r.get("version")) != plan.VERSION for r in rows):
        issues.append("mixed versions")
    if any(t.get("asof") != str(plan.predecessor(game, day)) for t in tags):
        issues.append("stale history")
    if any(any(t.get(k) != meta.get(k) for k in ("mode","count","learn","decision","size")) for t in tags):
        issues.append("inconsistent settings")
    count = int(meta.get("count", -1))
    if count not in range(4) or len(rows) != int(meta.get("size", -1)):
        issues.append("incomplete set")
        return issues
    required = {n for n, _ in model.STRATEGIES} | {model.CONTROL_NAME}
    required.update(f"Control {i}" for i in range(2, count+1))
    if meta.get("tuned") == "1":
        required.add(model.ADAPTIVE_NAME)
    if meta.get("mode") == "wheel" and count >= 2:
        required.update(plan.lotto_wheel.wheel_names(count))
    if meta.get("mode") == "random":
        required.update(f"Random sample {i}" for i in range(1, count+1))
    if names != required:
        issues.append("missing or unknown strategy")
    slots = sorted(int(t.get("slot", -1)) for t in tags if t.get("slot") != "0")
    if slots != list(range(1, count+1)):
        issues.append("invalid allocation")
    return issues


def paired_tail(a, b):
    """One-sided exact sign test for paired any-prize indicators."""
    wins = sum(x and not y for x,y in zip(a,b))
    losses = sum(y and not x for x,y in zip(a,b))
    n = wins + losses
    return sum(math.comb(n,k) for k in range(wins,n+1)) / 2**n


def decide(events):
    """Freeze the winner of one block before checking the following block."""
    default = model.JOINT_PRIORITY[0]
    n = len(events)
    blocks = n // BLOCK
    if blocks < 2:
        return default, f"collecting {n}/{2*BLOCK}"
    end = blocks*BLOCK
    train = events[end-2*BLOCK:end-BLOCK]
    test = events[end-BLOCK:end]
    def hits(sample, name):
        return [r[name] for r in sample]
    candidate = max(model.JOINT_PRIORITY[1:], key=lambda name: sum(hits(train, name)))
    # Allocate alpha over both games and successive looks, with a summable schedule.
    limit = .025/((blocks-1)*blocks)
    def passes(sample):
        return max(paired_tail(hits(sample, candidate), hits(sample, name))
                   for name in (default, model.CONTROL_NAME))
    p = passes(test)
    promote = passes(train) < .05/(len(model.JOINT_PRIORITY)-1) and p < limit
    status = "promote" if promote else "default"
    return (candidate if promote else default), f"{status} at {end}, tested {candidate}, p={p:.5g}, limit={limit:.5g}"


def priority(game, prior, existing, simulation=False):
    import lotto_plan as plan
    saved = groups(existing, game)
    events = []
    for day, whites, bonus in sorted(prior):
        rows = saved.get(str(day))
        if not rows or str(rows[0].get("version")) != plan.VERSION:
            continue
        meta = plan.metadata(rows[0])
        if meta.get("mode") != "coverage" or meta.get("tuned") != "1" or meta.get("count") != "1":
            continue
        if validate_set(game, day, rows, simulation):
            continue
        # Recompute against canonical results instead of trusting a potentially stale score file.
        events.append({r["strategy"]: score.score_line(game, day, *line(r), whites, bonus)["prize_tier"] != "none"
                       for r in rows})
    return decide(events)


def audit(folder, now=None):
    import lotto_plan as plan
    records = []
    for game in data.GAMES:
        picks = groups(score.read_picks(score.picks_path(folder)), game)
        scored = groups(score.read_scored(score.scored_path(folder)), game)
        results = {str(d):(w,b) for d,w,b in data.load_draws(game, folder)}
        expected = data.last_expected_draw(game, now)
        dates = set(map(str, expected_dates(game, expected))) | set(picks) | set(scored) | set(results)
        first = min(min(picks, default=str(START)), str(START))
        for key in sorted(dates):
            day = dt.date.fromisoformat(key)
            rows, done = picks.get(key, []), scored.get(key, [])
            outcome = results.get(key)
            issues = validate_set(game, day, rows) if rows else []
            if day <= expected and not outcome:
                issues.append("missing result")
            if key >= first and not rows and day <= expected:
                issues.append("missing suggestions")
            by_name = {r["strategy"]: r for r in done}
            if len(by_name) != len(done) or set(by_name)-{r["strategy"] for r in rows}:
                issues.append("duplicate or unmatched score")
            if done and not outcome:
                issues.append("score without result")
            if outcome:
                for row in rows:
                    match = by_name.get(row["strategy"])
                    if not match:
                        issues.append("missing score")
                        continue
                    correct = score.score_line(game, day, *line(row), *outcome)
                    if line(match) != line(row) or any(str(v) != match[k] for k,v in correct.items()):
                        issues.append("score mismatch")
            status = "pre-log" if key < first else ("pending" if not outcome else "scored")
            records.append(dict(game=game, target_date=key, result=" ".join(map(str,outcome[0]))+f" + {outcome[1]}" if outcome else "",
                                suggestions=len(rows), scored=len(done), status="gap" if issues else status,
                                issues=" | ".join(sorted(set(issues))),
                                decision=plan.metadata(rows[0]).get("decision","") if rows else ""))
    return records


def write(folder, now=None):
    rows = audit(folder, now)
    path = Path(folder)/"draw_audit.csv"
    tmp = path.with_suffix(".tmp")
    score._write_rows(str(tmp), FIELDS, rows)
    tmp.replace(path)
    return rows

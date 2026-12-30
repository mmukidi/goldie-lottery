"""Append-only research ledger. No v4 line is included in the spending plan."""
import datetime as dt
import json
from pathlib import Path

import lotto_data as data
import lotto_feedback as feedback
import lotto_plan as plan
import lotto_predictor as model
import lotto_score as score
import lotto_v4 as v4
from lotto_v4_replay import independent

PICKS = "v4_predictions.jsonl"
SCORES = "v4_scored.jsonl"


def records(folder, filename=PICKS):
    path = Path(folder) / filename
    result = {}
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                key = (row["game"], row["target_date"])
                if key in result:
                    raise ValueError(f"Duplicate v4 record {key}")
                result[key] = row
    return result


def _append(folder, filename, row):
    with (Path(folder) / filename).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")


def log(folder, games, jackpots, now=None):
    ledger = records(folder)
    original = score.read_picks(score.picks_path(folder))
    added = 0
    for game in games:
        clock = data._as_et(now)
        day = model.next_draw_date(game, model.default_start(clock))
        key = (game, str(day))
        if key in ledger or data.logging_closed(day, clock):
            continue
        saved = feedback.groups(original, game).get(str(day), [])
        chosen, _ = plan.active(game, day, saved)
        draws = data.load_draws(game, folder)
        if (not chosen or not draws or draws[0][0] != plan.predecessor(game, day)
                or len(draws) < v4.MIN_HISTORY):
            continue
        cfg = data.GAMES[game]
        history, _ = model.history_for(draws, day, 365, cfg)
        if len(history) < v4.MIN_HISTORY:
            continue
        prediction = v4.predict(game, day, draws)
        previous = {}
        for (g, date), row in sorted(ledger.items()):
            if g == game and date < str(day):
                previous.update({k: v[0] for k, v in row["independent"].items()})
        tuned = model.tune(draws, cfg, day, 365, 60) if model.build_tests(draws, cfg, day, 365, 60) else None
        isolated = independent(history, cfg, tuned, previous)
        pot = (jackpots.get("games") or {}).get(game) or {}
        cached = any(err.startswith(game + ":") for err in jackpots.get("errors", []))
        price = score.ticket_cost(game, day)
        snapshot = dict(prediction, independent=isolated, weekly_limit=plan.settings()[0],
                        planned_cost=price*len(chosen), price=price, research_cost=0,
                        annuity=pot.get("annuity"), cash=pot.get("cash"), source=pot.get("source"),
                        jackpot_status="missing" if not pot.get("annuity") else "cached" if cached else "observed",
                        original={r["strategy"]: feedback.line(r) for r in saved},
                        planned=[r["strategy"] for r in chosen])
        # Recheck after tuning. A result or cutoff may have arrived during computation.
        clock = data._as_et(now)
        if (data.logging_closed(day, clock) or data.load_draws(game, folder) != draws
                or key in records(folder)):
            continue
        snapshot["generated_at"] = score._stamp(clock)
        _append(folder, PICKS, snapshot)
        ledger[key] = snapshot
        added += 1
    return added


def settle(folder):
    scored = records(folder, SCORES)
    actual = {(g, str(d)): (d, w, b) for g in data.GAMES for d, w, b in data.load_draws(g, folder)}
    added = 0
    for key, row in records(folder).items():
        if key in scored or key not in actual:
            continue
        date, whites, bonus = actual[key]
        game = row["game"]
        if (data.logging_closed(date, dt.datetime.fromisoformat(row["generated_at"]))
                or row["asof"] != str(plan.predecessor(game, date))):
            raise ValueError(f"Unverified v4 snapshot {key}")
        def check(pick):
            return score.score_line(game, date, *pick, whites, bonus)
        result = dict(game=game, target_date=str(date), actual=[whites, bonus],
                      planned_cost=row["planned_cost"], planned=row["planned"],
                      annuity=row["annuity"], cash=row["cash"], jackpot_status=row["jackpot_status"],
                      v4=check(feedback.line(row)),
                      original={name: check(line) for name, line in row["original"].items()},
                      independent={name: check(line) for name, line in row["independent"].items()})
        _append(folder, SCORES, result)
        added += 1
    return added


def summary(game, day, ledger, scores):
    path = Path(__file__).parent / "research" / "v4" / f"{game}.json"
    replay = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    current = ledger.get((game, str(day)))
    settled = [row for (g, date), row in scores.items() if g == game and date < str(day)]
    return dict(current=current, replay=replay, settled=len(settled),
                prizes=sum(r["v4"]["prize_tier"] != "none" for r in settled),
                base=sum(int(r["v4"]["base_prize"] or 0) for r in settled))


def export(folder, reports):
    """Join immutable picks and results. Blanks mean unknown, never a purchase."""
    import csv
    fields = ["game", "target_date", "generated_at_et", "source", "strategy", "whites", "bonus",
              "annuity", "cash", "jackpot_status", "planned_line_cost", "weekly_limit",
              "actual_whites", "actual_bonus", "white_matches", "special_match", "prize_tier", "base_prize"]
    ledger, scored = records(folder), records(folder, SCORES)
    archive = {}
    # Use only same-target, pre-draw archived displays with matching picks.
    for path in sorted((Path(reports) / "archive").glob("*.json")):
        for block in json.loads(path.read_text(encoding="utf-8")).get("upcoming", []):
            key = (block.get("game"), block.get("date"))
            pot = block.get("plan") or {}
            if not key[1] or path.stem >= key[1] or not pot.get("annuity"):
                continue
            for line in block.get("lines") or []:
                stamp = line.get("generated_at")
                if stamp and line.get("whites") and line.get("bonus"):
                    w, b = feedback.line(line)
                    archive.setdefault((*key, stamp, tuple(w), b),
                                       dict(annuity=pot["annuity"], cash=pot.get("cash"),
                                            jackpot_status="archive " + path.stem))
    result = []

    def add(key, stamp, source, strategy, pick, cost, limit, outcome):
        w, b = pick
        pot = ledger.get(key)
        if not pot or (source != "v4 research" and pot["original"].get(strategy) != [w, b]):
            pot = archive.get((*key, stamp, tuple(w), b), {})
        result.append(dict(game=key[0], target_date=key[1], generated_at_et=stamp, source=source,
                           strategy=strategy, whites=" ".join(map(str, w)), bonus=b, annuity=pot.get("annuity"),
                           cash=pot.get("cash"), jackpot_status=pot.get("jackpot_status", "unknown"),
                           planned_line_cost=cost, weekly_limit=limit,
                           **{name: outcome.get(name) for name in fields[12:]}))

    for archived in (False, True):
        picks = score.archive_picks_path(folder) if archived else score.picks_path(folder)
        scores = score.archive_scored_path(folder) if archived else score.scored_path(folder)
        outcomes = {(r["game"], r["target_date"], r["strategy"]): r for r in score.read_scored(scores)}
        for row in score.read_picks(picks):
            key = row["game"], row["target_date"]
            meta = plan.metadata(row)
            cost = None
            if row.get("version") == "3" and "slot" in meta:
                cost = score.ticket_cost(key[0], dt.date.fromisoformat(key[1])) if int(meta["slot"]) else 0
            source = "archived" if archived else "v"+row["version"] if row.get("version") else "legacy"
            add(key, row["generated_at"], source, row["strategy"], feedback.line(row), cost,
                meta.get("limit"), outcomes.get((*key, row["strategy"]), {}))
    for key, row in ledger.items():
        outcome = scored.get(key, {})
        add(key, row["generated_at"], "v4 research", "Uniform fallback" if row["uniform"] else "Ensemble",
            feedback.line(row), 0, row["weekly_limit"], outcome.get("v4", {}))
        for name, pick in row["independent"].items():
            add(key, row["generated_at"], "v4 research", name, pick, 0, row["weekly_limit"],
                outcome.get("independent", {}).get(name, {}))
    with (Path(reports) / "prediction-history.csv").open("w", newline="", encoding="utf-8") as out:
        table = csv.DictWriter(out, fields, lineterminator="\n")
        table.writeheader()
        table.writerows(sorted(result, key=lambda r: (r["target_date"], r["game"], r["source"])))

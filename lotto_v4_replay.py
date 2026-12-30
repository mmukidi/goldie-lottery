"""Reproduce the historical Goldie v4 comparison without touching live logs."""
import argparse
import datetime as dt
import json
import math
import os
import random
from collections import Counter
from pathlib import Path

import lotto_data as data
import lotto_feedback as feedback
import lotto_plan as plan
import lotto_predictor as model
import lotto_research as research
import lotto_score as score
import lotto_v4 as v4


def independent(history, cfg, tuned, previous):
    """Legacy models in isolation, retaining each one's own freshness rule."""
    names = [n for n, _ in model.STRATEGIES] + ([model.ADAPTIVE_NAME] if tuned else [])
    result = {}
    for name in names:
        _, w, b = model.joint_lines(history, cfg, [name], tuned, previous)[0]
        result[name] = [w, b]
    return result


def freeze(game, draws, n):
    if plan.settings() != (20, 1, "coverage") or os.getenv("GOLDIE_POPULARITY", "1") != "1":
        raise ValueError("Benchmark requires the default $20 coverage policy, popularity on, one line")
    if len(draws) < n + v4.MIN_HISTORY or n < 1:
        raise ValueError("Not enough current-matrix draws")
    past, previous, cache = [], {}, {}
    for target, _, _ in reversed(draws[:n]):
        prior = [r for r in draws if r[0] < target]
        rows, tuned = plan.build(game, target, prior, past, simulation=True)
        selected, status = plan.active(game, target, rows)
        if len(selected) != 1:
            raise ValueError(status)
        history, _ = model.history_for(prior, target, 365, data.GAMES[game])
        isolated = independent(history, data.GAMES[game], tuned, previous)
        previous.update({name: pick[0] for name, pick in isolated.items()})
        past.extend(rows)
        pred = v4.predict(game, target, prior, cache)
        control = next(r for r in rows if r["strategy"] == model.CONTROL_NAME)
        picks = dict(v4=feedback.line(pred), v3=feedback.line(selected[0]),
                     random=feedback.line(control), **isolated)
        yield dict(target_date=str(target), asof=pred["asof"], game=game,
                   v3_strategy=selected[0]["strategy"], cost=score.ticket_cost(game, target),
                   weights=pred["weights"], predictions=picks)


def chance(game, n, trials=10000):
    """Simulate fair ticket outcomes from the exact joint match distribution."""
    cfg = data.GAMES[game]
    white = v4._null(cfg["whites"], 5, 1)
    bonus = 1/cfg["bonus"]
    probs = [p * q for p in white for q in (1-bonus, bonus)]
    day = cfg["matrix_start"]
    pay = [score.prize_for(game, day, i//2, bool(i%2)) for i in range(12)]
    seed = f"goldie-v4-random:{game}:{n}"
    rng = random.Random(seed)
    wins, amounts = [], []
    for _ in range(trials):
        hist = Counter(rng.choices(range(12), weights=probs, k=n))
        wins.append(sum(c for i, c in hist.items() if pay[i][0] != "none"))
        amounts.append(sum(c * (pay[i][1] or 0) for i, c in hist.items()))
    def interval(values):
        values.sort()
        return [values[int(q*(trials-1))] for q in (.025, .975)]
    return dict(trials=trials, seed=seed, prize_draws_95=interval(wins),
                base_95=interval(amounts), mean_prize_draws=round(sum(wins)/trials, 3))


def paired(left, right):
    # Exact paired test for the predeclared outcome of any prize on the draw.
    a = sum(x and not y for x, y in zip(left, right))
    b = sum(y and not x for x, y in zip(left, right))
    p = min(1., 2 * sum(math.comb(a+b, k) for k in range(min(a, b)+1))/2**(a+b))
    return dict(v4_only=a, other_only=b, p=round(p, 6), adjusted_p=round(min(1., p*4), 6))


def evaluate(game, frozen, draws):
    actual = {str(d): (d, w, b) for d, w, b in draws}
    methods = {}
    wins = {}
    for row in frozen:
        date, whites, bonus = actual[row["target_date"]]
        row["actual"] = [whites, bonus]
        row["outcomes"] = {}
        for name, (w, b) in row["predictions"].items():
            hit = score.score_line(game, date, w, b, whites, bonus)
            row["outcomes"][name] = [hit["white_matches"], hit["special_match"],
                                     hit["prize_tier"], hit["base_prize"]]
            m = methods.setdefault(name, dict(n=0, white_hits=0, bonus_hits=0, prize_draws=0,
                                               jackpots=0, base=0, cost=0, whites=set(), bonuses=set()))
            prize = hit["prize_tier"] != "none"
            wins.setdefault(name, []).append(prize)
            m["n"] += 1
            m["white_hits"] += hit["white_matches"]
            m["bonus_hits"] += hit["special_match"]
            m["prize_draws"] += int(prize)
            m["jackpots"] += int(hit["prize_tier"] == "jackpot")
            m["base"] += int(hit["base_prize"] or 0)
            m["cost"] += row["cost"]
            m["whites"].update(w)
            m["bonuses"].add(b)
    for m in methods.values():
        m["whites"], m["bonuses"] = len(m["whites"]), len(m["bonuses"])
        m["prize_rate_95"] = research.binomial_interval(m["prize_draws"], m["n"])
    return dict(start=frozen[0]["target_date"], end=frozen[-1]["target_date"],
                uniform=sum(not any(r["weights"].values()) for r in frozen),
                methods=methods, simulation=chance(game, len(frozen)),
                paired={name: paired(wins["v4"], wins[name]) for name in ("v3", "random")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=dt.date.fromisoformat, default=dt.date(2026, 12, 28))
    parser.add_argument("--draws", type=int, default=150)
    parser.add_argument("--game", choices=list(data.GAMES))
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--out", type=Path, default=Path("replay-v4"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for game in ([args.game] if args.game else data.GAMES):
        draws = [r for r in data.load_draws(game, args.data_dir) if r[0] <= args.through]
        frozen = list(freeze(game, draws, args.draws))
        report = evaluate(game, frozen, draws)
        with (args.out / f"{game}.jsonl").open("w", encoding="utf-8") as out:
            for row in frozen:
                print(json.dumps(row, separators=(",", ":")), file=out)
        (args.out / f"{game}.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
        print(game, report["start"], report["end"], "uniform", report["uniform"])
        for name in ("v4", "v3", "random"):
            print(name, report["methods"][name])
        print(report["simulation"], report["paired"])


if __name__ == "__main__":
    main()

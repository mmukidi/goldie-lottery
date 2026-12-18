"""Offline paired evaluation. Never writes a pick or changes model settings."""
import argparse
import datetime as dt
import math
import random
from collections import Counter
from functools import lru_cache

import lotto_data as data
import lotto_plan as plan
import lotto_score as score


def tickets(rows):
    return [(set(map(int, row["whites"].split())), int(row["bonus"])) for row in rows]


def grade(game, lines, whites, bonus):
    table = score._PB_PRIZES if game == "powerball" else score._MM_PRIZES
    prizes = [table[len(w & whites), b == bonus][1] for w, b in lines]
    return sum(x != 0 for x in prizes), sum(x or 0 for x in prizes), None in prizes


def replay(game, draws, days=365, learn=True, window=60, count=12):
    if count < 0:
        raise ValueError("negative replay count")
    past, pairs = [], []
    ordered = sorted(draws, reverse=True)
    skipped = 0
    for target, whites, bonus in reversed(ordered[:count or None]):
        prior = [r for r in ordered if r[0] < target]
        if (not prior or prior[0][0] != plan.predecessor(game, target)
                or len(plan.model.history_for(prior, target, days, data.GAMES[game])[0]) < 30):
            skipped += 1
            continue
        rows, _ = plan.build(game, target, prior, past, days, learn, window, simulation=True)
        past.extend(rows)
        selected, _ = plan.active(game, target, rows)
        if not selected:
            skipped += 1
            continue
        control = [r for r in rows if r["strategy"] == plan.model.CONTROL_NAME
                   or r["strategy"].startswith("Control ")]
        assert len(selected) == len(control)
        pairs.append((len(selected), *(grade(game, tickets(group), set(whites), bonus)
                                      for group in (selected, control))))
    return summarize(game, pairs, skipped, plan.settings()[2])


def summarize(game, pairs, skipped, mode):
    out = dict(draws=len(pairs), skipped=skipped, mode=mode,
               cost_each=sum(p[0] for p in pairs)*data.GAMES[game]["ticket_cost"])
    for i, key in enumerate(("plan", "control"), 1):
        out[key] = dict(prize_draws=sum(bool(p[i][0]) for p in pairs),
                        base_dollars=sum(p[i][1] for p in pairs), jackpots=sum(p[i][2] for p in pairs))
    wins = sum(bool(a[0]) and not b[0] for _, a, b in pairs)
    losses = sum(bool(b[0]) and not a[0] for _, a, b in pairs)
    n = wins + losses
    out["paired_two_sided_p"] = min(1, 2*sum(math.comb(n, k) for k in range(min(wins, losses)+1))/2**n)
    return out


def prospective(game, picks, draws):
    """Read frozen roles directly, independent of subsequent changes to the budget."""
    groups = {}
    for row in picks:
        if row["game"] == game and str(row["version"]) == plan.VERSION:
            groups.setdefault(row["target_date"], []).append(row)
    pairs = []
    skipped = 0
    for day, whites, bonus in draws:
        rows = groups.get(str(day), [])
        if not rows:
            continue
        count = int(plan.metadata(rows[0]).get("count", "0"))
        if not count:
            continue
        selected = [r for r in rows if int(plan.metadata(r).get("slot", "0"))]
        controls = [r for r in rows if r["strategy"] == plan.model.CONTROL_NAME
                    or r["strategy"].startswith("Control ")]
        if len(selected) != count or len(controls) != count:
            skipped += 1
            continue
        pairs.append((count, *(grade(game, tickets(group), set(whites), bonus)
                               for group in (selected, controls))))
    return summarize(game, pairs, skipped, "prospective")


def comparison_text(result):
    n = result["draws"]
    if not n:
        return "No completed v3 sets yet. Legacy lines stay in the separate strategy history."
    return (f"Across {n} drawings at ${result['cost_each']} per group, the plan won a prize on "
            f"{result['plan']['prize_draws']} draws and the equal-cost random set on "
            f"{result['control']['prize_draws']}. Paired two-sided p = {result['paired_two_sided_p']:.3g}. "
            + ("Insufficient data for conclusions." if n < 30 else "Exploratory comparison."))


def simulate(game, rows, trials, seed=17):
    """Independent draws for one fixed portfolio. Unmultiplied base amounts only."""
    if trials <= 0 or not rows:
        raise ValueError("need a nonempty plan and positive trial count")
    rng = random.Random(seed)
    cfg = data.GAMES[game]
    lines = tickets(rows)
    cost = cfg["ticket_cost"] * len(lines)
    stats = Counter(dict.fromkeys(("any", "multiple", "recover_base", "profit_base", "jackpots"), 0))
    total = streak = longest = 0
    for _ in range(trials):
        hits, base, jackpot = grade(game, lines, set(rng.sample(range(1, cfg["whites"]+1), 5)),
                                    rng.randint(1, cfg["bonus"]))
        stats["any"] += bool(hits)
        stats["multiple"] += hits > 1
        stats["recover_base"] += jackpot or base >= cost
        stats["profit_base"] += jackpot or base > cost
        stats["jackpots"] += jackpot
        total += base
        streak = 0 if hits else streak + 1
        longest = max(longest, streak)
    return dict(rates={k:v/trials for k,v in stats.items()}, longest_no_prize=longest,
                mean_base_excluding_jackpot=total/trials, trials=trials)


@lru_cache(maxsize=128)
def chance_band(pool, n):
    """Central 95% null prediction band for mean white hits, exact finite convolution."""
    pmf = [math.comb(5, k)*math.comb(pool-5, 5-k)/math.comb(pool, 5) for k in range(6)]
    dist = [1.]
    for _ in range(n):
        nxt = [0.] * (len(dist)+5)
        for i, mass in enumerate(dist):
            for j, prob in enumerate(pmf):
                nxt[i+j] += mass * prob
        dist = nxt
    result = []
    for q in (.025, .975):
        total = 0
        for i, mass in enumerate(dist):
            total += mass
            if total >= q:
                result.append(round(i/n, 4))
                break
    return result


def binomial_interval(hits, n):
    """Two-sided Clopper-Pearson interval by binomial CDF inversion."""
    def invert(k):
        lo, hi = 0., 1.
        for _ in range(48):
            p = (lo+hi)/2
            cdf = sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)
                                + i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1))
            if cdf > .025:
                lo = p
            else:
                hi = p
        return round(hi, 6)
    return [round(1-invert(n-hits), 6) if hits else 0., invert(hits) if hits < n else 1.]


def windows(draws, target):
    prior = sorted((r for r in draws if r[0] < target), reverse=True)
    samples = {str(n): prior[:n] for n in (10, 30, 60, 100)}
    samples["365 days"] = [r for r in prior if (target-r[0]).days <= 365]
    samples["current matrix"] = prior
    return {k: dict(draws=len(v), frequency=Counter(x for _, w, _ in v for x in w).most_common(5))
            for k, v in samples.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=1000000)
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()
    for game in data.GAMES:
        draws = data.load_draws(game, args.data_dir)
        target = plan.model.next_draw_date(game, draws[0][0]+dt.timedelta(days=1))
        print(game, windows(draws, target))
        rows, _ = plan.build(game, target, draws, [])
        chosen, status = plan.active(game, target, rows)
        print("Synthetic scenario", status)
        if chosen:
            print(simulate(game, chosen, args.trials))
            print("Random", simulate(game, rows[-len(chosen):], args.trials))

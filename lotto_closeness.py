"""How close a line came to the winning numbers, on a 0-100 scale.

Matching 0 or 1 white ball is what almost every line does, so match counts alone say
little after a few draws. Closeness also gives credit for near misses and for having
the winning draw's shape:

  exact white matches         10 each             (up to 50)
  near misses (off by one)     4 each              (only for winners not matched exactly)
  bonus ball                  10 exact, 3 if off by one
  odd/even split               5 if the same as the winning draw
  low/high split               5 if the same
  sum of the whites           up to 15, less the further the sum is from the winners'
  decades                     up to 15, the share of the winners' decades the line covers

Every line is compared with what a random line of the same typical shape scores (the
chance baseline). Goldie lines all pass the same shape filters, and typical-looking
lines earn shape points against typical draws whatever numbers they hold, so a plain
random line would be an unfair comparison.
"""
import functools
import math
import random
import statistics


def _sum_sd(pool):
    var = (pool ** 2 - 1) / 12
    return math.sqrt(5 * var * (pool - 5) / (pool - 1))


def closeness(pick_whites, pick_bonus, win_whites, win_bonus, pool, bonus_pool):
    """Score one line against one draw. Returns {"score": 0-100, parts...}."""
    pick = sorted(int(x) for x in pick_whites)
    win = sorted(int(x) for x in win_whites)
    exact = set(pick) & set(win)
    # Near misses: pair each unmatched winner with an unused pick one away.
    free = [x for x in pick if x not in exact]
    near = 0
    for w in [x for x in win if x not in exact]:
        for x in free:
            if abs(x - w) == 1:
                free.remove(x)
                near += 1
                break
    bonus = 10 if int(pick_bonus) == int(win_bonus) else (3 if abs(int(pick_bonus) - int(win_bonus)) == 1 else 0)
    odd = 5 if sum(x % 2 for x in pick) == sum(x % 2 for x in win) else 0
    low = 5 if sum(x <= pool // 2 for x in pick) == sum(x <= pool // 2 for x in win) else 0
    sum_pts = 15 * max(0.0, 1 - abs(sum(pick) - sum(win)) / (2 * _sum_sd(pool)))
    win_dec = {(x - 1) // 10 for x in win}
    dec_pts = 15 * len(win_dec & {(x - 1) // 10 for x in pick}) / len(win_dec)
    parts = {"exact": 10 * len(exact), "near": 4 * near, "bonus": bonus, "odd_even": odd,
             "low_high": low, "sum": round(sum_pts, 1), "decades": round(dec_pts, 1)}
    parts["numbers"] = parts["exact"] + parts["near"] + parts["bonus"]
    parts["shape"] = round(odd + low + sum_pts + dec_pts, 1)
    parts["score"] = round(min(100.0, parts["numbers"] + parts["shape"]), 1)
    parts["near_misses"] = near
    return parts


def typical_shape(c, pool, band):
    """The shape filters every Goldie strategy applies (see lotto_predictor.ok)."""
    c = sorted(c)
    return (2 <= sum(x % 2 for x in c) <= 3 and 2 <= sum(x <= pool // 2 for x in c) <= 3
            and band[0] <= sum(c) <= band[1]
            and sum(1 for a, b in zip(c, c[1:]) if b - a == 1) <= 1)


@functools.lru_cache(maxsize=None)
def sum_band(pool, samples=20000):
    """Middle half of a random line's sum, the typical band the strategies aim for."""
    rng = random.Random(pool)
    sums = sorted(sum(rng.sample(range(1, pool + 1), 5)) for _ in range(samples))
    return sums[samples // 4], sums[3 * samples // 4]


@functools.lru_cache(maxsize=None)
def chance(pool, bonus_pool, samples=20000, shaped=True):
    """Mean and spread of a random line's score against a random draw.

    shaped=True (the fair baseline for the strategies): the random line must pass the
    same shape filters as every Goldie line. Typical-looking lines score shape points
    against typical draws whatever numbers they hold, so a plain random line would make
    every strategy look better than it is. shaped=False is a plain random line.
    """
    p = chance_parts(pool, bonus_pool, samples, shaped)
    return p["score"], p["score_sd"]


@functools.lru_cache(maxsize=None)
def chance_parts(pool, bonus_pool, samples=20000, shaped=True):
    """Chance means and spreads of the total, the number part and the shape part."""
    rng = random.Random(pool * 1000 + bonus_pool + (1 if shaped else 0))
    band = sum_band(pool)
    got = {"score": [], "numbers": [], "shape": []}
    for _ in range(samples):
        a = rng.sample(range(1, pool + 1), 5)
        while shaped and not typical_shape(a, pool, band):
            a = rng.sample(range(1, pool + 1), 5)
        b = rng.sample(range(1, pool + 1), 5)
        part = closeness(a, rng.randint(1, bonus_pool), b, rng.randint(1, bonus_pool), pool, bonus_pool)
        for k in got:
            got[k].append(part[k])
    out = {}
    for k, v in got.items():
        out[k] = round(statistics.mean(v), 2)
        out[k + "_sd"] = round(statistics.pstdev(v), 2)
    return out


def leaderboard(rows, pool, bonus_pool, recent=10):
    """Rank strategies by average closeness. `rows` are scored lines for one game:
    dicts with strategy, target_date, whites, bonus, actual_whites, actual_bonus.

    The verdict ("fits chance" or not) uses only the number part (exact matches, near
    misses, bonus), compared with a random line. The shape part is shown beside a
    random line of the same typical shape; it can be earned by design, not by luck.
    """
    shaped = chance_parts(pool, bonus_pool)
    plain = chance_parts(pool, bonus_pool, shaped=False)
    by = {}
    for row in rows:
        if not row.get("actual_whites"):
            continue
        part = closeness(str(row["whites"]).split(), row["bonus"], str(row["actual_whites"]).split(),
                         row["actual_bonus"], pool, bonus_pool)
        by.setdefault(row["strategy"], []).append((row["target_date"], part, row))
    out = []
    for name, items in by.items():
        items.sort(key=lambda t: t[0])
        n = len(items)
        mean = lambda key, xs=items: statistics.mean(p[key] for _, p, _ in xs)
        best = max(items, key=lambda t: (t[1]["score"], t[0]))
        num = mean("numbers")
        out.append({
            "strategy": name, "draws": n,
            "avg": round(mean("score"), 1),
            "recent_avg": round(mean("score", items[-recent:]), 1),
            "numbers": round(num, 1),
            "shape": round(mean("shape"), 1),
            "best": best[1]["score"], "best_date": best[0],
            "best_line": f"{best[2]['whites']} + {best[2]['bonus']}",
            "z": round((num - plain["numbers"]) / (plain["numbers_sd"] / math.sqrt(n)), 2) if n else 0.0,
        })
    out.sort(key=lambda r: (-r["avg"], -r["draws"], r["strategy"]))
    return {"chance_mean": shaped["score"], "chance_sd": shaped["score_sd"],
            "plain_random": plain["score"],
            "chance_numbers": plain["numbers"], "chance_shape": shaped["shape"],
            "rows": out}

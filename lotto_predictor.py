#!/usr/bin/env python3
"""
Lottery predictor (for fun) - Powerball and Mega Millions
=========================================================
One script that:
  1. UPDATES its data files from the official NY Open Data lottery feeds
     (data.ny.gov), appending only draws it doesn't have yet.
  2. Builds a budgeted set and separate experimental lines.
  3. LOGS every guess before the draw, and SCORES them automatically on the
     next run once the real results arrive.
  4. Rebuilds an Excel workbook (draws, frequency, next picks, scorecard).
  5. Can backtest any strategy on past draws (--backtest).

Usage
-----
  python lotto_predictor.py                 # update data, predict next draws, write workbook
  python lotto_predictor.py --no-update     # skip the download (offline)
  python lotto_predictor.py --game powerball
  python lotto_predictor.py --date 2026-03-23   # what would it have guessed for that date?
  python lotto_predictor.py --backtest      # walk-forward test of every strategy
  python lotto_predictor.py --days 365      # history window (default 365 days)

Run it regularly (e.g. after each draw). The repo workflow does that; see README.
  A local cron still works, for example at 7 AM:
  0 7 * * *  cd /path/to/lotto_kit && python3 update_data.py --log-picks

Requires Python 3.9+. The Excel workbook needs:  pip install openpyxl
This is a for-fun math experiment. Every combination has identical odds; no formula
predicts lottery draws.
"""
import argparse, csv, itertools, math, os, random, statistics, sys
import datetime as dt
from collections import Counter

import lotto_data
from lotto_data import (
    FEED, GAMES, SALES_CUTOFF_HOUR_ET, add_draws, load_draws, now_et, parse_draw_text,
    parse_feed_row, save_draws, update_data,
)

HERE = os.path.dirname(os.path.abspath(__file__))


def data_path(game, data_dir):
    return lotto_data.draws_path(game, data_dir)


def ingest_file(game, path, data_dir):
    """Add draws from a text file. Accepts the feed's JSON, or lines like
    'YYYY-MM-DD 03 34 37 42 46 20' (five white balls then the bonus ball). Returns count added.

    Only the current number matrix is accepted (Powerball since 2015-10-07, Mega Millions since 2025-04-08).
    """
    with open(path, encoding="utf-8") as fh:
        parsed = parse_draw_text(game, fh.read())
    return add_draws(game, data_dir, parsed, current_only=True)

# --------------------------------------------------------------------------- dates
def next_draw_date(game, start_date):
    d = start_date
    while d.weekday() not in GAMES[game]["weekdays"]:
        d += dt.timedelta(days=1)
    return d

def default_start(now=None):
    n = now_et() if now is None else lotto_data._as_et(now)
    clock = n.replace(tzinfo=None) if getattr(n, "tzinfo", None) else n
    return clock.date() + dt.timedelta(days=1) if clock.hour >= SALES_CUTOFF_HOUR_ET else clock.date()

# --------------------------------------------------------------------------- scoring helpers
def zscores(d):
    vals = list(d.values())
    mu, sd = statistics.mean(vals), statistics.pstdev(vals) or 1
    return {k: (v - mu) / sd for k, v in d.items()}

def score_components(draws_numbers, pool_size, half=20):
    """Standardized frequency / due / hot-streak signals. draws_numbers is newest first."""
    N, k = len(draws_numbers), len(draws_numbers[0])
    freq = {n: 0 for n in range(1, pool_size + 1)}
    due = {n: N for n in freq}
    hot = {n: 0.0 for n in freq}
    seen = set()
    for i, nums in enumerate(draws_numbers):
        w = 0.5 ** (i / half)                     # hot-streak half-life in draws
        for n in nums:
            freq[n] += 1; hot[n] += w
            if n not in seen: due[n] = i; seen.add(n)
    gap = pool_size / k
    due = {n: due[n] / gap for n in due}
    return zscores(freq), zscores(due), zscores(hot)

def score_pool(draws_numbers, pool_size, wf=0.45, wd=0.25, wh=0.30, half=20):
    """Blend of the three signals. Defaults are the original formula."""
    zf, zd, zh = score_components(draws_numbers, pool_size, half)
    return {n: wf * zf[n] + wd * zd[n] + wh * zh[n] for n in zf}

def ok(combo, lo, hi, whites):
    """Shape filters used by every strategy."""
    c = sorted(combo)
    if not (lo <= sum(c) <= hi): return False                      # typical sum band
    if sum(x % 2 for x in c) not in (2, 3): return False           # 2-3 odd numbers
    if sum(x <= whites // 2 for x in c) not in (2, 3): return False   # 2-3 low numbers
    if sum(1 for a, b in zip(c, c[1:]) if b - a == 1) > 1: return False  # <=1 consecutive pair
    return True

def sum_band(H):
    s = sorted(sum(w) for w, _ in H)
    return s[int(.25 * (len(s) - 1))], s[int(.75 * (len(s) - 1))]

def best_combo(cands, value, lo, hi, whites):
    best, bv = None, -1e18
    for combo in itertools.combinations(cands, 5):
        if not ok(combo, lo, hi, whites): continue
        v = value(combo)
        if v > bv: best, bv = sorted(combo), v
    return best

def ew_scores(H, pool, half, use_bonus):
    sc = {n: 0.0 for n in range(1, pool + 1)}
    for i, (w, b) in enumerate(H):
        wt = 0.5 ** (i / half)
        for n in ([b] if use_bonus else w): sc[n] += wt
    return sc

def gaps(H, pool, use_bonus):
    g, seen = {n: len(H) for n in range(1, pool + 1)}, set()
    for i, (w, b) in enumerate(H):
        for n in ([b] if use_bonus else w):
            if n not in seen: g[n] = i; seen.add(n)
    return g

# --------------------------------------------------------------------------- strategies
# Each takes H = [(whites, bonus), ...] newest first, and the game config.
def s_formula(H, cfg):
    W, S = [w for w, _ in H], [[b] for _, b in H]
    lo, hi = sum_band(H)
    ws = score_pool(W, cfg["whites"]); ss = score_pool(S, cfg["bonus"])
    ranked = sorted(ws, key=ws.get, reverse=True)[:18]
    combo = best_combo(ranked, lambda c: sum(ws[x] for x in c), lo, hi, cfg["whites"])
    return combo, max(ss, key=ss.get)

def s_balanced(H, cfg):
    lo, hi = sum_band(H); nw = cfg["whites"]
    freq = Counter(x for w, _ in H for x in w)
    cands = sorted(range(1, nw + 1), key=lambda n: -freq.get(n, 0))[:24]
    med = statistics.median(sum(w) for w, _ in H)
    def val(c):
        dec = len({(x - 1) // 10 for x in c})
        return 3 * dec - abs(sum(c) - med) / 10 + 0.1 * sum(freq.get(x, 0) for x in c)
    combo = best_combo(cands, val, lo, hi, nw)
    pbf = Counter(b for _, b in H)
    mid = range(round(cfg["bonus"] * 0.3), round(cfg["bonus"] * 0.75))
    return combo, max(mid, key=lambda n: pbf.get(n, 0))

def s_overdue(H, cfg):
    lo, hi = sum_band(H)
    g = gaps(H, cfg["whites"], False)
    cands = sorted(g, key=lambda n: -g[n])[:16]
    combo = best_combo(cands, lambda c: sum(g[x] for x in c), lo, hi, cfg["whites"])
    gp = gaps(H, cfg["bonus"], True)
    return combo, max(gp, key=gp.get)

def s_hot(H, cfg):
    lo, hi = sum_band(H)
    sc = ew_scores(H, cfg["whites"], 8, False)
    cands = sorted(sc, key=lambda n: -sc[n])[:18]
    combo = best_combo(cands, lambda c: sum(sc[x] for x in c), lo, hi, cfg["whites"])
    ps = ew_scores(H, cfg["bonus"], 8, True)
    return combo, max(ps, key=ps.get)

def s_pairs(H, cfg):
    lo, hi = sum_band(H); nw = cfg["whites"]
    pairs = Counter(p for w, _ in H for p in itertools.combinations(w, 2))
    freq = Counter(x for w, _ in H for x in w)
    cands = sorted(range(1, nw + 1), key=lambda n: -freq.get(n, 0))[:22]
    val = lambda c: (sum(pairs.get(p, 0) for p in itertools.combinations(sorted(c), 2))
                     + 0.05 * sum(freq.get(x, 0) for x in c))
    combo = best_combo(cands, val, lo, hi, nw)
    pw = Counter()
    for w, b in H:
        ov = len(set(w) & set(combo)); pw[b] += ov * ov
    return combo, max(pw, key=lambda n: (pw[n], n))

def s_pattern(H, cfg):
    """Line that fits the recent shape patterns, built from the strongest recent numbers."""
    import lotto_patterns
    whites, bonus, _ = lotto_patterns.pattern_line(H, cfg)
    return whites, bonus

PATTERN_NAME = "Pattern match"
CONSENSUS_NAME = "Consensus vote"
VOTERS = ["Pattern match", "Formula (frequency + due + hot)", "Balanced profile", "Overdue gaps",
          "Hot streak (fast decay)", "Pair affinity"]


def midranks(scores):
    """Zero-based average ranks, including ties."""
    order = sorted(scores, key=scores.get, reverse=True)
    result = {}
    for _, group in itertools.groupby(order, key=scores.get):
        tied = list(group)
        rank = len(result) + (len(tied) - 1) / 2
        result.update(dict.fromkeys(tied, rank))
    return result


def rank_order(scores, history):
    order = sorted(scores)
    random.Random(repr(history[:3])).shuffle(order)
    return sorted(order, key=scores.get, reverse=True)


def combined(vectors, pool):
    # Collapse duplicates, then discount positively correlated rank signals.
    ranks = list({tuple(sorted(r.items())): r for r in map(midranks, vectors)}.values())
    center = (pool - 1) / 2
    norms = [math.sqrt(sum((v-center)**2 for v in r.values())) for r in ranks]
    votes = Counter()
    for i, r in enumerate(ranks):
        if not norms[i]:
            continue
        redundancy = sum(max(0, sum((r[k]-center)*(other[k]-center) for k in r)
                             / (norms[i]*norms[j]))
                         for j, other in enumerate(ranks) if norms[j])
        for k, rank in r.items():
            votes[k] += (pool-rank) / redundancy
    return {n: votes[n] for n in range(1, pool+1)}


def consensus_votes(H, cfg):
    white, bonus = [], []
    for name in VOTERS:
        ws, bonus_of, *_ = _profile(name, H, cfg, None)
        white.append(ws)
        bs = bonus_of(())
        if any(bs.values()):
            bonus.append(bs)
    return combined(white, cfg["whites"]), combined(bonus, cfg["bonus"])


def _consensus_profile(H, cfg):
    import lotto_patterns
    votes, bvotes = consensus_votes(H, cfg)
    prof = lotto_patterns.profile(H, cfg["whites"], cfg["bonus"])
    top = max(votes.values()) or 1
    pair = _pairs_profile(H, cfg)[2]
    # Votes first; the recent-pattern fit breaks near ties (one fit point ~ 4% of a top vote).
    return (votes, (lambda combo: bvotes),
            (lambda c: sum(votes[x] for x in c) / top + 0.2 * lotto_patterns.fit(c, prof) + 0.02 * pair(c)), 18, False)


def s_consensus(H, cfg):
    """Numbers most strategies agree on, shaped like recent draws."""
    ws, bonus_of, value, limit, _ = _consensus_profile(H, cfg)
    lo, hi = sum_band(H)
    cands = sorted(ws, key=lambda n: (-ws[n], n))[:limit]
    combo = best_combo(cands, value, lo, hi, cfg["whites"]) or sorted(cands[:5])
    bs = bonus_of(combo)
    return list(combo), max(bs, key=lambda n: (bs[n], -n))


STRATEGIES = [
    (PATTERN_NAME, s_pattern),
    (CONSENSUS_NAME, s_consensus),
    ("Formula (frequency + due + hot)", s_formula),
    ("Balanced profile", s_balanced),
    ("Overdue gaps", s_overdue),
    ("Hot streak (fast decay)", s_hot),
    ("Pair affinity", s_pairs),
]
STRATEGY_HELP = {
    "Consensus vote": "Every strategy ranks all the numbers; each number collects votes (Borda count). The line uses the top vote-getters that best fit the shape of recent draws.",
    "Pattern match": "Fits what the last 25 draws mostly looked like (odd/even, low/high, sum, consecutive pair or not, repeats from the last draw, decades, shared last digits), using numbers strong in the last 10/25/50/100 draws, numbers that tend to follow the latest draw's numbers, and recurring pairs.",
    "Formula (frequency + due + hot)": "45% frequency + 25% due + 30% hot-streak score; best combo passing shape filters.",
    "Balanced profile": "Frequent numbers; most decade variety, sum near the median.",
    "Overdue gaps": "Numbers unseen the longest; bonus ball unseen the longest.",
    "Hot streak (fast decay)": "Recent draws weighted heavily (half-life 8 draws).",
    "Pair affinity": "Combo whose numbers have appeared together most often.",
    "Random quick pick (control)": "Uniform random line, seeded by game and draw date. It is the control: if no strategy beats it over time, none of them is doing anything.",
    "Adaptive (self-tuning)": "Re-tunes the formula's weights and hot-streak speed on recent draws (walk-forward); only adopts a change if it beats the default by a wide statistical margin.",
}
ADAPTIVE_NAME = "Adaptive (self-tuning)"
CONTROL_NAME = "Random quick pick (control)"
ALL_NAMES = [n for n, _ in STRATEGIES] + [ADAPTIVE_NAME, CONTROL_NAME]


def control_line(game, target, cfg):
    """A uniform random line, the same every time for one game and draw date.

    It is logged and scored like any strategy but never played inside the spending
    cap. It does not avoid numbers other lines took, so it stays truly uniform.
    """
    rng = random.Random(f"{game}:{target.isoformat()}")
    whites = sorted(rng.sample(range(1, cfg["whites"] + 1), 5))
    return whites, rng.randint(1, cfg["bonus"])

# --------------------------------------------------------------------------- history window
def history_for(draws, target, days, cfg):
    start = max(target - dt.timedelta(days=days), cfg["matrix_start"])
    return [(w, b) for d, w, b in draws if start <= d < target], start

# --------------------------------------------------------------------------- self-tuning
# The script "learns" from each new winning draw like this: for the last `window` draws it
# replays history (using only draws BEFORE each one), asks how highly the formula ranked the
# numbers that actually won, and searches a small grid of weights / hot-streak speeds for the
# setting that ranked the winners best. The metric is the average rank of the winning numbers
# as a share of the pool (0 = always ranked first, 0.50 = no better than random).
# Because lottery draws are random, most grid settings will only look better by luck, and
# the best of ~38 tries looks better by luck far more often than any single one. A fixed
# z >= 2.5 bar (p = 0.006 for one test) lets a pure-luck setting through about 1 time in 4
# when 38 are tried. So the bar is Bonferroni-corrected for the number of settings tried:
# a change is adopted only when it beats the default by z >= Z_ADOPT (about 3.0), which
# keeps the chance of adopting noise near 5% per tuning run. Otherwise the default is kept.
GRID_WEIGHTS = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (.45, .25, .30), (.5, .25, .25), (.25, .5, .25),
                (.25, .25, .5), (.34, .33, .33), (.6, .2, .2), (.2, .2, .6), (0, .5, .5),
                (.5, 0, .5), (.5, .5, 0)]
GRID_HALF = [8, 20, 40]
DEFAULT_PARAMS = (0.45, 0.25, 0.30, 20)
N_CANDIDATES = len(GRID_WEIGHTS) * len(GRID_HALF) - 1


def bonferroni_z(tests, alpha=0.05, floor=2.5):
    """One-sided z bar that keeps the family-wise false-positive rate near `alpha`."""
    tests = max(1, int(tests))
    return round(max(floor, statistics.NormalDist().inv_cdf(1 - alpha / tests)), 2)


Z_ADOPT = bonferroni_z(N_CANDIDATES)

def rank_pct(scores, winners):
    pos = midranks(scores)
    return statistics.mean(pos[w] for w in winners) / (len(pos) - 1)

def build_tests(draws, cfg, target, days, window):
    chrono = sorted([x for x in draws if x[0] < target], key=lambda x: x[0])
    tests = []
    for d, w, b in chrono[-window:]:
        H, _ = history_for(draws, d, days, cfg)
        if len(H) >= 30: tests.append((H, w, b))
    return tests

def eval_params(params, tests, cfg, bonus, cache=None):
    wf, wd, wh, half = params
    out = []
    cache = {} if cache is None else cache
    for index, (H, w, b) in enumerate(tests):
        key = index, half, bonus
        if key not in cache:
            sample = [[bb] for _, bb in H] if bonus else [ww for ww, _ in H]
            cache[key] = score_components(sample, cfg["bonus" if bonus else "whites"], half)
        f, d, h = cache[key]
        sc = {n: wf*f[n]+wd*d[n]+wh*h[n] for n in f}
        out.append(rank_pct(sc, [b] if bonus else w))
    return out

def tune(draws, cfg, target, days, window=60):
    tests = build_tests(draws, cfg, target, days, window)
    if not tests:
        raise ValueError("not enough prior draws to tune")
    res = {}
    cache = {}
    for key, bonus in (("whites", False), ("bonus", True)):
        base = eval_params(DEFAULT_PARAMS, tests, cfg, bonus, cache)
        best, best_z, best_vals = DEFAULT_PARAMS, 0.0, base
        for wts in GRID_WEIGHTS:
            for half in GRID_HALF:
                p = (*wts, half)
                if p == DEFAULT_PARAMS: continue
                vals = eval_params(p, tests, cfg, bonus, cache)
                diffs = [a - b for a, b in zip(base, vals)]      # >0 means candidate ranks winners better
                sd = statistics.pstdev(diffs) or 1e-9
                z = statistics.mean(diffs) / (sd / math.sqrt(len(diffs)))
                if z > best_z: best, best_z, best_vals = p, z, vals
        adopted = len(tests) >= 30 and best_z >= Z_ADOPT
        res[key] = dict(params=best if adopted else DEFAULT_PARAMS, adopted=adopted, z=best_z,
                        best_candidate=best, default_metric=statistics.mean(base),
                        chosen_metric=statistics.mean(best_vals if adopted else base),
                        candidate_metric=statistics.mean(best_vals), n=len(tests))
    return res

def make_adaptive(tuned):
    def s_adaptive(H, cfg):
        lo, hi = sum_band(H)
        ws = score_pool([w for w, _ in H], cfg["whites"], *tuned["whites"]["params"])
        ss = score_pool([[b] for _, b in H], cfg["bonus"], *tuned["bonus"]["params"])
        ranked = sorted(ws, key=ws.get, reverse=True)[:18]
        combo = best_combo(ranked, lambda c: sum(ws[x] for x in c), lo, hi, cfg["whites"])
        return combo, max(ss, key=ss.get)
    return s_adaptive

# Canonical order for coverage selection and display.
JOINT_PRIORITY = [
    "Pattern match",
    "Consensus vote",
    ADAPTIVE_NAME,
    "Formula (frequency + due + hot)",
    "Balanced profile",
    "Overdue gaps",
    "Hot streak (fast decay)",
    "Pair affinity",
]

LUCKY = (7, 11)


def popularity_flags(combo, pool, previous=()):
    """Patterns many players pick. A line with fewer flags is less likely to share a jackpot.
    Same odds of winning; this only matters for how many people would split a prize."""
    c = sorted(combo)
    flags = []
    low = sum(1 for x in c if x <= 31)
    if low >= 4:
        flags.append(f"{low} numbers 31 or under (birthdays)")
    flags.extend(f"has {x}" for x in LUCKY if x in c)
    if sum(1 for x in c if x % 5 == 0) >= 3:
        flags.append("3+ multiples of 5")
    run = best = 1
    for a, b in zip(c, c[1:]):
        run = run + 1 if b - a == 1 else 1
        best = max(best, run)
    if best >= 3:
        flags.append(f"run of {best}")
    d = [b - a for a, b in zip(c, c[1:])]
    if any(d[i] == d[i + 1] == d[i + 2] for i in range(2)):
        flags.append("evenly spaced")
    if max(Counter(x % 10 for x in c).values()) >= 3:
        flags.append("3+ same last digit")
    if max(Counter((x - 1) // 10 for x in c).values()) >= 4:
        flags.append("4+ in one decade")
    if set(c) in [set(p) for p in previous]:
        flags.append("a past winning line")
    return flags


# A logged line must change at least this many numbers from the same strategy's previous line.
FRESH_CHANGES = 2
# Among lines within this share of the best value, prefer the one with fewer popularity flags.
POPULAR_TOLERANCE = 0.02


def _passes(combo, lo, hi, pool, level):
    """Shape filters, loosened one constraint at a time. Level 5 is any 5 distinct numbers."""
    c = sorted(combo)
    if len(set(c)) != 5:
        return False
    if level >= 5:
        return True
    if level < 4 and not (lo <= sum(c) <= hi):
        return False
    if level < 3 and sum(x % 2 for x in c) not in (2, 3):
        return False
    if level < 2 and sum(x <= pool // 2 for x in c) not in (2, 3):
        return False
    if level < 1 and sum(1 for a, b in zip(c, c[1:]) if b - a == 1) > 1:
        return False
    return True

def _best_in(cands, value, lo, hi, pool, level, previous=None, past=()):
    """Best combo at this filter level.

    previous: the strategy's last logged line; a combo sharing more than
      5 - FRESH_CHANGES numbers with it is skipped, so lines don't go stale.
    Among combos whose value is within POPULAR_TOLERANCE of the best, the one with
    the fewest popularity flags wins (fewer people would share a prize).
    """
    if len(cands) < 5:
        return None
    keep = 5 - FRESH_CHANGES
    prev = set(previous or ())
    scored = []
    for combo in itertools.combinations(cands, 5):
        if not _passes(combo, lo, hi, pool, level):
            continue
        if prev and len(prev & set(combo)) > keep:
            continue
        scored.append((value(combo), tuple(sorted(combo))))
    if not scored:
        return None
    top = max(v for v, _ in scored)
    low = min(v for v, _ in scored)
    cutoff = top - POPULAR_TOLERANCE * max(abs(top - low), 1e-9)
    near = [(v, c) for v, c in scored if v >= cutoff]
    if os.getenv("GOLDIE_POPULARITY", "1") == "0":
        return max(near, key=lambda vc: vc[0])[1]
    near.sort(key=lambda vc: (len(popularity_flags(vc[1], pool, past)), -vc[0], vc[1]))
    return near[0][1]

def _select_whites(scores, value, limit, lo, hi, pool, blocked, previous=None, past=()):
    """Best remaining combo. Filters loosen before a white ball may repeat;
    the freshness rule is dropped only if nothing else fits."""
    ranked = rank_order(scores, past)
    unused = [n for n in ranked if n not in blocked]
    for prev in ((previous, None) if previous else (None,)):
        for level in range(6):
            width = limit if level == 0 else min(len(unused), max(limit, 12) + level * 4)
            width = min(len(unused), max(width, 5), 26)
            found = _best_in(unused[:width], value, lo, hi, pool, level, prev, past)
            if found:
                return found
    chosen = []
    for n in unused + ranked:
        if n in chosen:
            continue
        chosen.append(n)
        if len(chosen) == 5:
            return tuple(sorted(chosen))
    while len(chosen) < 5:
        chosen.append(chosen[-1] if chosen else 1)
    return tuple(sorted(chosen[:5]))

def _select_bonus(scores, blocked, high_tie=False):
    ranked = sorted(scores, key=lambda n: (-scores[n], -n if high_tie else n))
    for n in ranked:
        if n not in blocked:
            return n
    return ranked[0]

def _formula_profile(H, cfg, white_params, bonus_params):
    ws = score_pool([w for w, _ in H], cfg["whites"], *white_params)
    ss = score_pool([[b] for _, b in H], cfg["bonus"], *bonus_params)
    return ws, (lambda combo: ss), (lambda c: sum(ws[x] for x in c)), 18, False

def _balanced_profile(H, cfg):
    freq = Counter(x for w, _ in H for x in w)
    ws = {n: freq.get(n, 0) for n in range(1, cfg["whites"] + 1)}
    med = statistics.median(sum(w) for w, _ in H)
    def value(c):
        dec = len({(x - 1) // 10 for x in c})
        return 3 * dec - abs(sum(c) - med) / 10 + 0.1 * sum(freq.get(x, 0) for x in c)
    pbf = Counter(b for _, b in H)
    mid = set(range(round(cfg["bonus"] * 0.3), round(cfg["bonus"] * 0.75)))
    ss = {n: pbf.get(n, 0) + (1000 if n in mid else 0) for n in range(1, cfg["bonus"] + 1)}
    return ws, (lambda combo: ss), value, 24, False

def _overdue_profile(H, cfg):
    g = gaps(H, cfg["whites"], False)
    gp = gaps(H, cfg["bonus"], True)
    return g, (lambda combo: gp), (lambda c: sum(g[x] for x in c)), 16, False

def _hot_profile(H, cfg):
    ws = ew_scores(H, cfg["whites"], 8, False)
    ps = ew_scores(H, cfg["bonus"], 8, True)
    return ws, (lambda combo: ps), (lambda c: sum(ws[x] for x in c)), 18, False

def _pairs_profile(H, cfg):
    pairs = Counter(p for w, _ in H for p in itertools.combinations(w, 2))
    freq = Counter(x for w, _ in H for x in w)
    ws = {n: freq.get(n, 0) for n in range(1, cfg["whites"] + 1)}
    def value(c):
        ordered = tuple(sorted(c))
        return (sum(pairs.get(p, 0) for p in itertools.combinations(ordered, 2))
                + 0.05 * sum(freq.get(x, 0) for x in c))
    def bonus_scores(combo):
        pw = Counter()
        wanted = set(combo)
        for w, b in H:
            pw[b] += len(set(w) & wanted) ** 2
        return {n: pw.get(n, 0) for n in range(1, cfg["bonus"] + 1)}
    return ws, bonus_scores, value, 22, True

def _pattern_profile(H, cfg):
    import lotto_patterns
    prof = lotto_patterns.profile(H, cfg["whites"], cfg["bonus"])
    return (prof["scores"], (lambda combo: prof["bonus"]),
            (lambda c: lotto_patterns.value(c, prof)), 20, False)

def _profile(name, H, cfg, tuned):
    if name == "Pattern match":
        return _pattern_profile(H, cfg)
    if name == CONSENSUS_NAME:
        return _consensus_profile(H, cfg)
    if name in (ADAPTIVE_NAME, "Formula (frequency + due + hot)"):
        if name == ADAPTIVE_NAME and tuned:
            return _formula_profile(H, cfg, tuned["whites"]["params"], tuned["bonus"]["params"])
        return _formula_profile(H, cfg, DEFAULT_PARAMS, DEFAULT_PARAMS)
    if name == "Balanced profile":
        return _balanced_profile(H, cfg)
    if name == "Overdue gaps":
        return _overdue_profile(H, cfg)
    if name == "Hot streak (fast decay)":
        return _hot_profile(H, cfg)
    if name == "Pair affinity":
        return _pairs_profile(H, cfg)
    raise KeyError(name)

def joint_lines(H, cfg, names, tuned=None, previous=None):
    """One line per name, spread across the pool.

    Whites are not shared, and each line gets a different bonus ball, as long
    as the pool allows it. A strategy keeps its own ranking and takes the best
    combo still available. Shape filters loosen before any number is repeated.
    previous: {strategy: last logged whites}; each line changes at least
    FRESH_CHANGES numbers from it. Near-equal lines prefer fewer popular patterns.
    Backtests do not call this.
    """
    previous = previous or {}
    past = [tuple(sorted(w)) for w, _ in H]
    lo, hi = sum_band(H)
    order = [name for name in JOINT_PRIORITY if name in names]
    order.extend(name for name in names if name not in order)
    used_w, used_b = set(), set()
    picked = {}
    for name in order:
        ws, bonus_of, value, limit, high_tie = _profile(name, H, cfg, tuned)
        combo = _select_whites(ws, value, limit, lo, hi, cfg["whites"], used_w, previous.get(name), past)
        bonus = _select_bonus(bonus_of(combo), used_b, high_tie)
        picked[name] = (list(combo), int(bonus))
        used_w.update(combo)
        used_b.add(bonus)
    return [(name, picked[name][0], picked[name][1]) for name in names]

def learn_note(tuned):
    w, b = tuned["whites"], tuned["bonus"]
    def one(x, label):
        if x["adopted"]:
            wf, wd, wh, half = x["params"]
            return (f"{label}: adopted weights freq {wf:.2f}/due {wd:.2f}/hot {wh:.2f}, half-life {half} "
                    f"(z={x['z']:.2f}, bar {Z_ADOPT} after {N_CANDIDATES} settings tried; "
                    f"winners ranked in top {100 * x['chosen_metric']:.1f}% vs {100 * x['default_metric']:.1f}% default)")
        return (f"{label}: no setting beat the default by a reliable margin (best of {N_CANDIDATES} settings looked like z={x['z']:.2f}, needs {Z_ADOPT}); "
                f"winners ranked in top {100 * x['default_metric']:.1f}% on average; random = 50%")
    return one(w, "white balls") + " | " + one(b, "bonus ball")

def audit(game, draws, days, n_test, window):
    """Honest out-of-sample test of self-tuning: tune using only data before each test draw."""
    cfg = GAMES[game]
    chrono = [r for r in sorted(draws, key=lambda x: x[0])[-n_test:] if build_tests(draws, cfg, r[0], days, window)]
    if not chrono:
        print("Insufficient history for audit")
        return
    adap_w, base_w, adap_rank, base_rank, adopted = [], [], [], [], 0
    for d, w, b in chrono:
        tuned = tune(draws, cfg, d, days, window)
        H, _ = history_for(draws, d, days, cfg)
        c, _ = make_adaptive(tuned)(H, cfg); c0, _ = s_formula(H, cfg)
        adap_w.append(len(set(w) & set(c))); base_w.append(len(set(w) & set(c0)))
        sa = score_pool([x for x, _ in H], cfg["whites"], *tuned["whites"]["params"])
        sb = score_pool([x for x, _ in H], cfg["whites"])
        adap_rank.append(rank_pct(sa, w)); base_rank.append(rank_pct(sb, w))
        adopted += tuned["whites"]["adopted"]
    n = len(chrono)
    print(f"\n{cfg['label']} out-of-sample audit over the last {n} draws (tuned using only earlier draws):")
    print(f"  Self-tuning changed the default weights in {adopted} of {n} draws")
    print(f"  Winning white numbers ranked in top: adaptive {100 * statistics.mean(adap_rank):.1f}% | default formula {100 * statistics.mean(base_rank):.1f}% | random 50.0%")
    print(f"  Avg white matches per guess:         adaptive {statistics.mean(adap_w):.2f} | default formula {statistics.mean(base_w):.2f} | random {25 / cfg['whites']:.2f}")

def review(game, draws, days, k):
    """Where did the model go wrong on the last k draws, and which signal was closest?"""
    cfg = GAMES[game]
    chrono = sorted(draws, key=lambda x: x[0])[-k:]
    agg = {"frequency": [], "due": [], "hot streak": [], "blended formula": []}
    print(f"\n{cfg['label']} - review of the last {len(chrono)} draws (model sees only earlier draws):")
    for d, w, b in chrono:
        H, _ = history_for(draws, d, days, cfg)
        if len(H) < 30: continue
        zf, zd, zh = score_components([x for x, _ in H], cfg["whites"])
        blend = score_pool([x for x, _ in H], cfg["whites"])
        order = sorted(blend, key=blend.get, reverse=True); pos = {n: i + 1 for i, n in enumerate(order)}
        print(f"\n  {d:%a %Y-%m-%d}: winning {' '.join(f'{x:02d}' for x in w)} + {b:02d}")
        print("    Where the formula ranked each winner (1 = top pick of "
              f"{cfg['whites']}): " + ", ".join(f"{x:02d}->#{pos[x]}" for x in w))
        for label, sc in (("frequency", zf), ("due", zd), ("hot streak", zh), ("blended formula", blend)):
            agg[label].append(rank_pct(sc, w))
        for name, f in STRATEGIES:
            c, pb = f(H, cfg)
            print(f"    {name:34s} guessed {' '.join(f'{x:02d}' for x in c)} + {pb:02d}: "
                  f"{len(set(c) & set(w))} white match(es), bonus {'hit' if pb == b else 'miss'}")
    if agg["blended formula"]:
        print("\n  Average rank of winning numbers by signal (lower is closer; random = 50%):")
        for label, vals in sorted(agg.items(), key=lambda kv: statistics.mean(kv[1])):
            print(f"    {label:16s} top {100 * statistics.mean(vals):.1f}%")

# --------------------------------------------------------------------------- backtest
def backtest(game, draws, days, start_after=40):
    cfg = GAMES[game]
    chrono = sorted(draws, key=lambda x: x[0])
    random.seed(11)
    res = {n: dict(w=[], b=[]) for n, _ in STRATEGIES}
    rw, rb = [], []
    for i, (d, w, b) in enumerate(chrono):
        H, _ = history_for(draws, d, days, cfg)
        if len(H) < start_after: continue
        for name, f in STRATEGIES:
            c, pb = f(H, cfg)
            res[name]["w"].append(len(set(w) & set(c))); res[name]["b"].append(pb == b)
        c = random.sample(range(1, cfg["whites"] + 1), 5)
        rw.append(len(set(w) & set(c))); rb.append(random.randint(1, cfg["bonus"]) == b)
    return res, rw, rb

# --------------------------------------------------------------------------- prediction log
LOG_FIELDS = ["game", "target_date", "strategy", "whites", "bonus", "generated_at"]

def load_log(path):
    if not os.path.exists(path): return []
    with open(path, newline="") as f: return list(csv.DictReader(f))

def append_log(path, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new: w.writeheader()
        w.writerows(rows)

def scored_log(log, all_draws):
    """Attach actual results and match counts to each logged prediction."""
    out = []
    for r in log:
        g = r["game"]; td = dt.date.fromisoformat(r["target_date"])
        actual = next(((w, b) for d, w, b in all_draws.get(g, []) if d == td), None)
        pw = [int(x) for x in r["whites"].split()]; pb = int(r["bonus"])
        row = dict(r, target=td, pw=pw, pb=pb, actual=actual)
        if actual:
            row["wm"] = len(set(pw) & set(actual[0])); row["bm"] = pb == actual[1]
        out.append(row)
    return sorted(out, key=lambda x: (x["target"], x["game"]))

# --------------------------------------------------------------------------- workbook
def write_workbook(path, all_draws, preds, scored, days, asof_start):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        print("  (openpyxl not installed - skipping Excel file. Run: pip install openpyxl)")
        return False
    F = "Arial"
    hf = Font(name=F, bold=True, color="FFFFFF"); hfill = PatternFill("solid", fgColor="1F3864")
    body = Font(name=F); bold = Font(name=F, bold=True); blue = Font(name=F, bold=True, color="0000FF")
    thin = Side(style="thin", color="BBBBBB"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    ctr = Alignment(horizontal="center", vertical="center", wrap_text=True)
    bfill = {"powerball": "F8CBAD", "megamillions": "FFE699"}
    wb = Workbook(); wb.remove(wb.active)

    # ---- Next Picks
    ws = wb.create_sheet("Next Picks")
    ws["A1"] = "Guesses for the next draws"; ws["A1"].font = Font(name=F, bold=True, size=14)
    ws["A2"] = f"Generated {dt.datetime.now():%Y-%m-%d %H:%M}. For-fun experiment; every combination has identical odds."
    ws["A2"].font = Font(name=F, italic=True)
    r = 4
    for g, p in preds.items():
        cfg = GAMES[g]
        ws.cell(r, 1, f"{cfg['label']}  -  draw on {p['target']:%a %Y-%m-%d} ({cfg['draw_time']})").font = Font(name=F, bold=True, size=12)
        ws.cell(r + 1, 1, f"Based on {p['n']} draws from {p['start']:%Y-%m-%d} to {p['last']:%Y-%m-%d}").font = Font(name=F, italic=True)
        heads = ["Strategy", "Ball 1", "Ball 2", "Ball 3", "Ball 4", "Ball 5", cfg["bonus_name"], "Sum", "How it picks"]
        for c, h in enumerate(heads, start=1):
            cell = ws.cell(r + 2, c, h); cell.font = hf; cell.fill = hfill; cell.alignment = ctr; cell.border = box
        for i, (name, combo, bonus) in enumerate(p["picks"]):
            rr = r + 3 + i
            ws.cell(rr, 1, ("* " if name in p.get("active", ()) else "") + name)
            for c, v in enumerate(combo, start=2): ws.cell(rr, c, v)
            ws.cell(rr, 7, bonus); ws.cell(rr, 8, f"=SUM(B{rr}:F{rr})"); ws.cell(rr, 9, STRATEGY_HELP.get(name, "Additional sample or wheel line"))
            for c in range(1, 10):
                cell = ws.cell(rr, c); cell.border = box
                cell.font = blue if 2 <= c <= 7 else body
                cell.alignment = ctr if 2 <= c <= 8 else Alignment(vertical="center", wrap_text=(c == 9))
            ws.cell(rr, 7).fill = PatternFill("solid", fgColor=bfill[g])
        if p.get("learn_note"):
            ws.cell(r + 3 + len(p["picks"]), 1, "Learning check: " + p["learn_note"]).font = Font(name=F, italic=True, size=9)
        r += max(13, len(p["picks"])+5)
    for col, w in zip("ABCDEFGHI", [34, 8, 8, 8, 8, 8, 12, 8, 70]): ws.column_dimensions[col].width = w

    # ---- Draw sheets
    ranges = {}
    for g in preds:
        cfg = GAMES[g]
        sh = wb.create_sheet(f"{cfg['label']} Draws")
        for c, h in enumerate(["Draw Date", "Day", "Ball 1", "Ball 2", "Ball 3", "Ball 4", "Ball 5", cfg["bonus_name"], "Sum of 5"], start=1):
            cell = sh.cell(1, c, h); cell.font = hf; cell.fill = hfill; cell.alignment = ctr
        rows = all_draws[g]
        for i, (d, w, b) in enumerate(rows, start=2):
            sh.cell(i, 1, d).number_format = "yyyy-mm-dd"
            sh.cell(i, 2, f'=TEXT(A{i},"ddd")')
            for c, v in enumerate(w, start=3): sh.cell(i, c, v)
            sh.cell(i, 8, b); sh.cell(i, 9, f"=SUM(C{i}:G{i})")
            for c in range(1, 10):
                sh.cell(i, c).font = body
                if c > 1: sh.cell(i, c).alignment = Alignment(horizontal="center")
            sh.cell(i, 8).fill = PatternFill("solid", fgColor=bfill[g]); sh.cell(i, 8).font = bold
        sh.freeze_panes = "A2"; sh.auto_filter.ref = f"A1:I{len(rows) + 1}"
        for col, w in zip("ABCDEFGHI", [13, 7, 8, 8, 8, 8, 8, 12, 12]): sh.column_dimensions[col].width = w
        ranges[g] = (sh.title, len(rows) + 1)

    # ---- Frequency (formulas, window starts at the date in B3)
    fs = wb.create_sheet("Frequency")
    fs["A1"] = "Number frequency inside the analysis window"; fs["A1"].font = Font(name=F, bold=True, size=14)
    fs["A3"] = "Window starts (edit to change):"; fs["A3"].font = bold
    fs["D3"] = asof_start; fs["D3"].number_format = "yyyy-mm-dd"; fs["D3"].font = blue
    fs["D3"].fill = PatternFill("solid", fgColor="FFFF00")
    col = 1
    for g in preds:
        cfg = GAMES[g]; sheet, last = ranges[g]; q = f"'{sheet}'"
        for c, h in enumerate([f"{cfg['label']} number", "White ball count", f"{cfg['bonus_name']} count"], start=col):
            cell = fs.cell(5, c, h); cell.font = hf; cell.fill = hfill; cell.alignment = ctr
        for n in range(1, cfg["whites"] + 1):
            rr = 5 + n
            fs.cell(rr, col, n)
            fs.cell(rr, col + 1, f"=SUMPRODUCT(({q}!$A$2:$A${last}>=$D$3)*({q}!$C$2:$G${last}={get_col(col)}{rr}))")
            if n <= cfg["bonus"]:
                fs.cell(rr, col + 2, f"=SUMPRODUCT(({q}!$A$2:$A${last}>=$D$3)*({q}!$H$2:$H${last}={get_col(col)}{rr}))")
            for c in range(col, col + 3): fs.cell(rr, c).font = body; fs.cell(rr, c).alignment = Alignment(horizontal="center")
        for c, w in zip(range(col, col + 3), [16, 16, 18]): fs.column_dimensions[get_col(c)].width = w
        col += 4
    fs.row_dimensions[5].height = 32; fs.freeze_panes = "A6"

    # ---- Scorecard
    sc = wb.create_sheet("Scorecard")
    sc["A1"] = "Prediction scorecard"; sc["A1"].font = Font(name=F, bold=True, size=14)
    sc["A2"] = ("Every guess is logged before its draw and scored automatically when results arrive. "
                "Match columns are computed by the script on each run.")
    sc["A2"].font = Font(name=F, italic=True)
    heads = ["Game", "Draw date", "Strategy", "Guess (white balls)", "Bonus", "Actual white balls", "Actual bonus", "White matches", "Bonus match"]
    for c, h in enumerate(heads, start=1):
        cell = sc.cell(4, c, h); cell.font = hf; cell.fill = hfill; cell.alignment = ctr
    for i, s in enumerate(scored, start=5):
        sc.cell(i, 1, GAMES[s["game"]]["label"]); sc.cell(i, 2, s["target"]).number_format = "yyyy-mm-dd"
        sc.cell(i, 3, s["strategy"]); sc.cell(i, 4, " ".join(f"{x:02d}" for x in s["pw"])); sc.cell(i, 5, s["pb"])
        if s["actual"]:
            sc.cell(i, 6, " ".join(f"{x:02d}" for x in s["actual"][0])); sc.cell(i, 7, s["actual"][1])
            sc.cell(i, 8, s["wm"]); sc.cell(i, 9, "Yes" if s["bm"] else "No")
        else:
            sc.cell(i, 6, "awaiting draw")
        for c in range(1, 10):
            sc.cell(i, c).font = body
            if c != 3: sc.cell(i, c).alignment = Alignment(horizontal="center")
    last_log = 4 + len(scored)
    r0 = last_log + 3
    sc.cell(r0 - 1, 1, "Summary by strategy (scored guesses only)").font = Font(name=F, bold=True, size=12)
    for c, h in enumerate(["Game", "Strategy", "Guesses scored", "Avg white matches", "Random benchmark", "Bonus hits"], start=1):
        cell = sc.cell(r0, c, h); cell.font = hf; cell.fill = hfill; cell.alignment = ctr
    rr = r0 + 1
    rng = lambda col: f"${col}$5:${col}${max(last_log, 5)}"
    for g in preds:
        for name in ALL_NAMES:
            sc.cell(rr, 1, GAMES[g]["label"]); sc.cell(rr, 2, name)
            sc.cell(rr, 3, f'=COUNTIFS({rng("A")},A{rr},{rng("C")},B{rr},{rng("H")},">=0")')
            sc.cell(rr, 4, f'=IFERROR(AVERAGEIFS({rng("H")},{rng("A")},A{rr},{rng("C")},B{rr}),"")')
            sc.cell(rr, 5, f"=25/{GAMES[g]['whites']}")
            sc.cell(rr, 6, f'=COUNTIFS({rng("A")},A{rr},{rng("C")},B{rr},{rng("I")},"Yes")')
            sc.cell(rr, 4).number_format = "0.00"; sc.cell(rr, 5).number_format = "0.00"
            for c in range(1, 7):
                sc.cell(rr, c).font = body
                if c > 2: sc.cell(rr, c).alignment = Alignment(horizontal="center")
            rr += 1
    for col_, w in zip("ABCDEFGHI", [16, 34, 18, 24, 18, 24, 14, 14, 12]): sc.column_dimensions[col_].width = w
    sc.freeze_panes = "A5"

    # ---- About
    ab = wb.create_sheet("About")
    lines = ["About this workbook",
             "Rebuilt by lotto_predictor.py each run. Data source: NY Open Data lottery datasets (data.ny.gov).",
             f"Analysis window: last {days} days before the target draw. Mega Millions data starts 2025-04-08 (current number format).",
             "Strategies: " + "; ".join(f"{k} = {v}" for k, v in STRATEGY_HELP.items()),
             "Powerball and Mega Ball are drawn from separate drums, so the bonus ball can equal one of the white numbers.",
             "No strategy has predictive power. Odds: Powerball 1 in 292,201,338; Mega Millions 1 in 290,472,336."]
    for i, t in enumerate(lines, start=1):
        ab.cell(i, 1, t).font = Font(name=F, bold=(i == 1), size=13 if i == 1 else 10)
        ab.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ab.column_dimensions["A"].width = 130
    wb.save(path)
    return True

def get_col(n):
    from openpyxl.utils import get_column_letter
    return get_column_letter(n)

# --------------------------------------------------------------------------- main
LEARN_FIELDS = ["run_at", "game", "target_date", "scope", "adopted", "wf", "wd", "wh", "half",
                "winners_rank_pct_default", "winners_rank_pct_chosen", "tests"]

def append_learning_log(path, game, target, tuned):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LEARN_FIELDS)
        if new: w.writeheader()
        for scope in ("whites", "bonus"):
            t = tuned[scope]; wf, wd, wh, half = t["params"]
            w.writerow(dict(run_at=dt.datetime.now().isoformat(timespec="seconds"), game=game,
                            target_date=target.isoformat(), scope=scope, adopted=int(t["adopted"]),
                            wf=wf, wd=wd, wh=wh, half=half,
                            winners_rank_pct_default=round(t["default_metric"], 4),
                            winners_rank_pct_chosen=round(t["chosen_metric"], 4), tests=t["n"]))

def main(argv=None):
    ap = argparse.ArgumentParser(description="Lottery predictor (for fun)")
    ap.add_argument("--game", choices=["powerball", "megamillions", "both"], default="both")
    ap.add_argument("--days", type=int, default=365, help="history window in days (default 365)")
    ap.add_argument("--no-update", action="store_true", help="skip downloading new draws")
    ap.add_argument("--date", help="predict for the first draw on/after this date (YYYY-MM-DD); past dates allowed")
    ap.add_argument("--replay-count", type=int, default=12, help="recent replay draws, 0 for full history")
    ap.add_argument("--backtest", action="store_true", help="walk-forward test of every strategy")
    ap.add_argument("--data-dir", default=os.path.join(HERE, "data"))
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    ap.add_argument("--no-log", action="store_true", help="do not record these guesses in the prediction log")
    ap.add_argument("--no-learn", action="store_true", help="skip the self-tuning step (faster)")
    ap.add_argument("--learn-window", type=int, default=60, help="draws used to tune the adaptive strategy (default 60)")
    ap.add_argument("--review", nargs="?", const=3, type=int, metavar="K", help="show where the model went wrong on the last K draws (default 3)")
    ap.add_argument("--audit", nargs="?", const=12, type=int, metavar="N", help="out-of-sample test of self-tuning on the last N draws (default 12, slow)")
    ap.add_argument("--remind", action="store_true", help="only act if a draw is TOMORROW (ET); print a short reminder with the guesses")
    ap.add_argument("--ingest", nargs=2, action="append", metavar=("GAME", "FILE"),
                    help="add draws from a text/JSON file (use with --no-update when the feed is unreachable)")
    ap.add_argument("--study", nargs=2, type=int, metavar=("TRAIN_YEAR", "TEST_YEAR"), help="train on one year, test on another (writes <game>_study_*.xlsx)")
    ap.add_argument("--no-workbook", action="store_true", help="do not write the Excel workbook")
    a = ap.parse_args(argv)
    games = list(GAMES) if a.game == "both" else [a.game]
    os.makedirs(a.out, exist_ok=True)

    all_draws, preds = {}, {}
    ingest = {g: f for g, f in (a.ingest or [])}
    for g in GAMES:
        if g in ingest:
            print(f"[{GAMES[g]['label']}] ingest: added {ingest_file(g, ingest[g], a.data_dir)} draw(s) from {ingest[g]}")
        if g in games and not a.no_update:
            n, msg = update_data(g, a.data_dir)
            print(f"[{GAMES[g]['label']}] update: {msg}")
        all_draws[g] = load_draws(g, a.data_dir)

    if a.backtest:
        import lotto_research
        for g in games:
            print(g, lotto_research.replay(g, all_draws[g], a.days, not a.no_learn, a.learn_window, a.replay_count))
        return 0

    if a.study:
        import lotto_study
        for g in games: lotto_study.run(g, all_draws[g], a.days, a.study[0], a.study[1], a.out, a.data_dir)
        return 0
    if a.review is not None:
        for g in games: review(g, all_draws[g], a.days, a.review)
        return 0
    if a.audit is not None:
        for g in games: audit(g, all_draws[g], a.days, a.audit, a.learn_window)
        return 0

    start = dt.date.fromisoformat(a.date) if a.date else default_start()
    if a.remind:
        tomorrow = now_et().date() + dt.timedelta(days=1)
        start = tomorrow
        due = [g for g in games if tomorrow.weekday() in GAMES[g]["weekdays"]]
        if not due:
            nxt = ", ".join(f"{GAMES[g]['label']} {next_draw_date(g, tomorrow):%a %b %d}" for g in games)
            print(f"NO_DRAW_TOMORROW. No reminder needed. Next draws: {nxt}")
            return 0
        games = due
    log_path = os.path.join(a.data_dir, "picks_log.csv")
    window_start = None
    for g in games:
        cfg = GAMES[g]
        target = next_draw_date(g, start)
        H, wstart = history_for(all_draws[g], target, a.days, cfg)
        if len(H) < 30:
            print(f"[{cfg['label']}] not enough history ({len(H)} draws) - need at least 30."); continue
        import lotto_plan, lotto_score
        existing = lotto_score.read_picks(log_path)
        rows = [r for r in existing if r["game"] == g and r["target_date"] == str(target)]
        tuned = note = None
        fresh = not rows
        if fresh:
            try:
                rows, tuned = lotto_plan.build(g, target, all_draws[g], existing, a.days, not a.no_learn, a.learn_window)
            except ValueError as error:
                print(cfg["label"], error)
                continue
            if tuned:
                note = learn_note(tuned)
        play, status = lotto_plan.active(g, target, rows)
        print(status, "· * marks planned lines. Other lines are research only.")
        picks = [(r["strategy"], list(map(int, r["whites"].split())), int(r["bonus"])) for r in rows]
        dates = [d for d, _, _ in all_draws[g] if wstart <= d < target]
        preds[g] = dict(target=target, picks=picks, active={r["strategy"] for r in play}, status=status, n=len(H), start=min(dates), last=max(dates), learn_note=note)
        if tuned and not a.no_log and not a.date:
            append_learning_log(os.path.join(a.data_dir, "learning_log.csv"), g, target, tuned)
        window_start = wstart if window_start is None else min(window_start, wstart)
        print(f"\n{cfg['label']} - draw {target:%a %Y-%m-%d} ({cfg['draw_time']}); {len(H)} draws from {min(dates)} to {max(dates)}")
        for name, combo, bonus in picks:
            print("*" if any(r["strategy"] == name for r in play) else " ", f" {name:34s} {' '.join(f'{x:02d}' for x in combo)}  + {bonus:02d}   (sum {sum(combo)})")
        if note: print(f"  Learning check: {note}")
        actual = next(((w, b) for d, w, b in all_draws[g] if d == target), None)
        if actual:
            print(f"  Actual result for {target}: {' '.join(f'{x:02d}' for x in actual[0])} + {actual[1]:02d}")
            for name, combo, bonus in picks:
                print(f"    {name:34s} white matches {len(set(combo) & set(actual[0]))}, {cfg['bonus_name']} {'hit' if bonus == actual[1] else 'miss'}")
        if not a.no_log and picks and fresh and target == next_draw_date(g, default_start()):
            added, status = lotto_score.commit_pick_set(log_path, rows, now=now_et(), actual_known=actual is not None)
            if added:
                print(f"\nLogged {added} new guess(es) to {log_path}")
            elif status == "exists":
                print(f"\n[{cfg['label']}] picks for {target.isoformat()} are already logged; left unchanged")
            elif status == "cutoff":
                print(f"\n[{cfg['label']}] sales cutoff has passed for {target.isoformat()}; not logging")

    scored = scored_log(load_log(log_path), all_draws)
    done = [s for s in scored if s["actual"]]
    if done:
        print("\nScorecard so far (logged guesses with results):")
        for g in games:
            for name in ALL_NAMES:
                rows = [s for s in done if s["game"] == g and s["strategy"] == name]
                if rows:
                    print(f"  {GAMES[g]['label']:14s} {name:34s} {len(rows)} scored, avg white matches "
                          f"{statistics.mean(s['wm'] for s in rows):.2f} (random {25 / GAMES[g]['whites']:.2f})")
    if a.remind and preds:
        lines = ["LOTTERY REMINDER (for-fun guesses; every combination has identical odds)"]
        for g, p in preds.items():
            cfg = GAMES[g]
            lines.append(f"{cfg['label']} draw TOMORROW, {p['target']:%a %b %d} at {cfg['draw_time']}. "
                         f"Based on {p['n']} draws ({p['start']} to {p['last']}).")
            lines.append(p["status"])
            for name, combo, bonus in p["picks"]:
                if name not in p["active"]:
                    continue
                lines.append(f"  {name}: {' '.join(f'{x:02d}' for x in combo)} + {cfg['bonus_name']} {bonus:02d}")
            if p.get("learn_note"): lines.append("  Learning: " + p["learn_note"])
        msg = "\n".join(lines)
        print("\n" + msg)
        with open(os.path.join(a.out, "reminder.txt"), "w") as f: f.write(msg + "\n")
    if preds and not a.no_workbook:
        path = os.path.join(a.out, f"{games[0]}_workbook.xlsx" if len(games) == 1 else "lottery_workbook.xlsx")
        if write_workbook(path, {g: all_draws[g] for g in preds}, preds, [s for s in scored if s["game"] in preds],
                          a.days, window_start):
            print(f"\nWorkbook written: {path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())

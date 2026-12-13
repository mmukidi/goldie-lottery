"""Patterns in recent winning draws, measured over the last 10, 25, 50 and 100 draws.

Every finding is shown next to what a fair draw would give over the same number of
draws, so a pattern that is only noise looks like noise. A finding "stands out" only
when it clears a z bar corrected for how many findings were checked.

The Pattern match strategy (in lotto_predictor) builds its line from `profile()`:
the shape most recent draws had (odd/even, low/high, sum, consecutive numbers,
repeats from the last draw) and the numbers those draws favoured (recent hits,
numbers that tend to follow the last draw's numbers, recurring pairs).

H is always a list of (whites, bonus) pairs, newest first.
"""
import functools
import itertools
import math
import random
import statistics
from collections import Counter

WINDOWS = (10, 25, 50, 100)
PROFILE_WINDOW = 25        # shape targets come from the last 25 draws
SIM_SAMPLES = 60000

PATTERN_NOTE = (
    "Patterns are counted over the last 10, 25, 50 and 100 draws and set beside what a fair "
    "draw gives over the same draws. Most land close to chance, because each draw is independent. "
    "Pattern match builds its line from them for fun; the odds stay the same."
)


# ------------------------------------------------------------------------ chance baselines
def _comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def hypergeom_pmf(pool, good, k):
    """P(j of the 5 drawn are 'good') for j = 0..5."""
    total = _comb(pool, 5)
    return [_comb(good, j) * _comb(pool - good, 5 - j) / total for j in range(6)]


def p_consecutive(pool):
    """Chance a draw has at least one pair of consecutive numbers."""
    return 1 - _comb(pool - 4, 5) / _comb(pool, 5)


@functools.lru_cache(maxsize=None)
def _simulated(pool):
    """Chance rates for shape features that have no tidy formula (seeded, so stable)."""
    rng = random.Random(pool * 7919)
    digit = decade = arith = 0
    dec_counts = Counter()
    for _ in range(SIM_SAMPLES):
        c = sorted(rng.sample(range(1, pool + 1), 5))
        if max(Counter(x % 10 for x in c).values()) >= 2:
            digit += 1
        dec_counts[len({(x - 1) // 10 for x in c})] += 1
        d = [b - a for a, b in zip(c, c[1:])]
        if any(d[i] == d[i + 1] for i in range(3)):
            arith += 1
    return {
        "shared_digit": digit / SIM_SAMPLES,
        "arith3": arith / SIM_SAMPLES,
        "decades": {k: v / SIM_SAMPLES for k, v in dec_counts.items()},
    }


_ND = statistics.NormalDist()


def _clip(z):
    return max(-6.0, min(6.0, z))


def _z_from_tail(p_tail, sign):
    p_tail = min(max(p_tail, 1e-12), 0.5)
    return _clip(sign * _ND.inv_cdf(1 - p_tail))


def _binom_tail(k, n, p, upper=True):
    js = range(k, n + 1) if upper else range(0, k + 1)
    return sum(_comb(n, j) * p ** j * (1 - p) ** (n - j) for j in js)


def _z_rate(hits, n, p):
    """Exact binomial: how unusual `hits` in `n` tries is, as a signed z."""
    if n == 0 or p <= 0 or p >= 1:
        return 0.0
    if hits >= n * p:
        return _z_from_tail(_binom_tail(hits, n, p, True), 1)
    return _z_from_tail(_binom_tail(hits, n, p, False), -1)


def _z_max(hits, n, p, choices):
    """Like _z_rate for the largest of `choices` counts (the hottest of 69 numbers is
    always high; this asks how high the hottest should be by chance)."""
    if n == 0 or p <= 0 or p >= 1:
        return 0.0
    p_high = 1 - (1 - _binom_tail(hits, n, p, True)) ** choices      # P(top count >= hits)
    if p_high < 0.5:
        return _z_from_tail(p_high, 1)
    p_low = _binom_tail(hits, n, p, False) ** choices                  # P(top count <= hits)
    return _z_from_tail(p_low, -1) if p_low < 0.5 else 0.0


def _z_poisson(count, lam):
    if lam <= 0:
        return 0.0
    if lam > 50:                       # normal approximation is fine for large counts
        return _clip((count - lam) / math.sqrt(lam))
    def cdf(k):
        term, total = math.exp(-lam), 0.0
        for j in range(0, k + 1):
            if j:
                term *= lam / j
            total += term
        return total
    if count >= lam:
        return _z_from_tail(1 - cdf(count - 1) if count > 0 else 1.0, 1)
    return _z_from_tail(cdf(count), -1)


def _z_mean(mean, n, mu, var):
    if n == 0 or var <= 0:
        return 0.0
    return (mean - mu) / math.sqrt(var / n)


def bar_for(tests, alpha=0.05):
    """Two-sided z bar for `tests` findings, Bonferroni-corrected (at least 2.5)."""
    tests = max(1, tests)
    return round(max(2.5, statistics.NormalDist().inv_cdf(1 - alpha / (2 * tests))), 2)


# ------------------------------------------------------------------------ small helpers
def _odd(c):
    return sum(x % 2 for x in c)


def _low(c, pool):
    return sum(x <= pool // 2 for x in c)


def _has_consecutive(c):
    s = sorted(c)
    return any(b - a == 1 for a, b in zip(s, s[1:]))


def _deltas(c):
    s = sorted(c)
    return [s[0]] + [b - a for a, b in zip(s, s[1:])]


def _finding(key, label, observed, chance, z, lean=None):
    return {"key": key, "label": label, "observed": observed, "chance": chance,
            "z": round(z, 2), "lean": lean}


# ------------------------------------------------------------------------ one window
def window_findings(H, pool, bonus_pool, window):
    """Findings for the last `window` draws of H (newest first)."""
    W = H[:window]
    n = len(W)
    if n < 5:
        return []
    whites = [w for w, _ in W]
    out = []
    sim = _simulated(pool)

    # Repeats from the draw before (needs the draw before each one).
    pairs = [(H[i][0], H[i + 1][0]) for i in range(min(window, len(H) - 1))]
    if pairs:
        reps = [len(set(a) & set(b)) for a, b in pairs]
        mu = 25 / pool
        var = 5 * (5 / pool) * ((pool - 5) / pool) * ((pool - 5) / (pool - 1))
        share = sum(r >= 1 for r in reps) / len(reps)
        p1 = 1 - hypergeom_pmf(pool, 5, 0)[0]
        out.append(_finding(
            "repeat", "Numbers repeated from the draw before",
            f"{statistics.mean(reps):.2f} per draw ({100 * share:.0f}% of draws had one)",
            f"{mu:.2f} per draw ({100 * p1:.0f}%)",
            _z_mean(statistics.mean(reps), len(reps), mu, var),
            lean=round(statistics.mean(reps))))

    # Consecutive numbers.
    hits = sum(_has_consecutive(c) for c in whites)
    p = p_consecutive(pool)
    out.append(_finding("consecutive", "Draws with two consecutive numbers",
                        f"{hits} of {n} ({100 * hits / n:.0f}%)", f"{100 * p:.0f}%",
                        _z_rate(hits, n, p), lean=hits / n >= 0.5))

    # Odd/even and low/high splits: the most common split, against its chance rate.
    for key, label, fn, good in (
            ("odd", "Most common odd/even split", _odd, (pool + 1) // 2),
            ("low", f"Most common low/high split (low = 1-{pool // 2})",
             lambda c: _low(c, pool), pool // 2)):
        counts = Counter(fn(c) for c in whites)
        top, top_n = max(counts.items(), key=lambda kv: (kv[1], -abs(kv[0] - 2.5)))
        p = hypergeom_pmf(pool, good, 5)[top]
        word, other = ("odd", "even") if key == "odd" else ("low", "high")
        out.append(_finding(key, label, f"{top} {word} / {5 - top} {other} in {top_n} of {n} draws",
                            f"{100 * p:.0f}% of draws", _z_max(top_n, n, p, 2), lean=top))

    # Sum of the five whites.
    sums = [sum(c) for c in whites]
    mu = 5 * (pool + 1) / 2
    var = 5 * ((pool ** 2 - 1) / 12) * (pool - 5) / (pool - 1)
    q = sorted(sums)
    band = (q[len(q) // 4], q[(3 * len(q)) // 4])
    out.append(_finding("sum", "Sum of the five whites",
                        f"average {statistics.mean(sums):.0f}, middle half {band[0]}-{band[1]}",
                        f"average {mu:.0f}", _z_mean(statistics.mean(sums), n, mu, var), lean=band))

    # Decades covered.
    decs = Counter(len({(x - 1) // 10 for x in c}) for c in whites)
    top, top_n = max(decs.items(), key=lambda kv: kv[1])
    p = sim["decades"].get(top, 0)
    out.append(_finding("decades", "Most common number of decades in a line",
                        f"{top} decades in {top_n} of {n} draws", f"{100 * p:.0f}% of draws",
                        _z_max(top_n, n, p, 2), lean=top))

    # Shared last digit and evenly spaced runs.
    hits = sum(max(Counter(x % 10 for x in c).values()) >= 2 for c in whites)
    p = sim["shared_digit"]
    out.append(_finding("digit", "Draws where two numbers share a last digit",
                        f"{hits} of {n} ({100 * hits / n:.0f}%)", f"{100 * p:.0f}%",
                        _z_rate(hits, n, p), lean=hits / n >= 0.5))
    digits = Counter(x % 10 for c in whites for x in c)
    per_digit = {d: sum(1 for x in range(1, pool + 1) if x % 10 == d) for d in range(10)}
    best_d = max(range(10), key=lambda d: (digits[d] - 5 * n * per_digit[d] / pool, -d))
    out.append(_finding("hot_digit", "Last digit seen most often",
                        f"ending in {best_d}: {digits[best_d]} times",
                        f"about {5 * n * per_digit[best_d] / pool:.1f}",
                        _z_max(digits[best_d], 5 * n, per_digit[best_d] / pool, 10), lean=best_d))
    hits = sum(any(d[i] == d[i + 1] for i in range(3))
               for d in ([b - a for a, b in zip(sorted(c), sorted(c)[1:])] for c in whites))
    p = sim["arith3"]
    out.append(_finding("arith", "Draws with three evenly spaced numbers in a row",
                        f"{hits} of {n} ({100 * hits / n:.0f}%)", f"{100 * p:.0f}%", _z_rate(hits, n, p)))

    # Hot and cold numbers in the window.
    freq = Counter(x for c in whites for x in c)
    p = 5 / pool
    hot = sorted(range(1, pool + 1), key=lambda x: (-freq[x], x))[:5]
    out.append(_finding("hot", "Most frequent numbers",
                        ", ".join(f"{x:02d} ({freq[x]}x)" for x in hot),
                        f"about {n * p:.1f} each", _z_max(freq[hot[0]], n, p, pool), lean=hot))
    zeros = [x for x in range(1, pool + 1) if freq[x] == 0]
    exp_zero = pool * (1 - p) ** n
    out.append(_finding("cold", "Numbers not drawn at all",
                        f"{len(zeros)}" + (f" ({', '.join(f'{x:02d}' for x in zeros[:8])}"
                                           f"{', ...' if len(zeros) > 8 else ''})" if zeros else ""),
                        f"about {exp_zero:.1f}", _z_poisson(len(zeros), exp_zero), lean=zeros))

    # Pairs and triples that came up together more than once.
    pc = Counter(p2 for c in whites for p2 in itertools.combinations(sorted(c), 2))
    rep_pairs = sorted((k for k, v in pc.items() if v >= 2), key=lambda k: (-pc[k], k))
    pp = 20 / (pool * (pool - 1))
    exp_pairs = _comb(pool, 2) * (1 - (1 - pp) ** n - n * pp * (1 - pp) ** (n - 1))
    out.append(_finding("pairs", "Pairs drawn together 2+ times",
                        f"{len(rep_pairs)}" + (": " + ", ".join(f"{a:02d}-{b:02d}" + (f" ({pc[(a, b)]}x)" if pc[(a, b)] > 2 else "")
                                                               for a, b in rep_pairs[:6]) if rep_pairs else ""),
                        f"about {exp_pairs:.1f}",
                        _z_poisson(len(rep_pairs), exp_pairs), lean=rep_pairs[:10]))
    tc = Counter(t for c in whites for t in itertools.combinations(sorted(c), 3))
    rep_tri = sorted((k for k, v in tc.items() if v >= 2), key=lambda k: (-tc[k], k))
    pt = 60 / (pool * (pool - 1) * (pool - 2))
    exp_tri = _comb(pool, 3) * (1 - (1 - pt) ** n - n * pt * (1 - pt) ** (n - 1))
    out.append(_finding("triples", "Triples drawn together 2+ times",
                        f"{len(rep_tri)}" + (": " + ", ".join("-".join(f"{x:02d}" for x in t) for t in rep_tri[:4]) if rep_tri else ""),
                        f"about {exp_tri:.2f}",
                        _z_poisson(len(rep_tri), exp_tri), lean=rep_tri[:5]))

    # Followers: what was drawn right after the latest draw's numbers came up before.
    # Each earlier draw that shared a number with the latest draw counts once.
    latest = set(H[0][0])
    follow, seen = Counter(), 0
    for i in range(1, min(window, len(H) - 1) + 1):
        if set(H[i][0]) & latest:
            seen += 1
            for x in H[i - 1][0]:
                follow[x] += 1
    if follow:
        top = sorted(follow, key=lambda x: (-follow[x], x))[:5]
        expected = seen * 5 / pool
        fz = _z_max(follow[top[0]], seen, 5 / pool, pool)
        out.append(_finding("followers", "Drawn most often right after the latest numbers appeared",
                            ", ".join(f"{x:02d} ({follow[x]}x)" for x in top),
                            f"about {expected:.1f} each", fz, lean=top))

    # Gaps: numbers waiting much longer than usual.
    last_seen = {}
    for i, c in enumerate(H):
        for x in c[0]:
            last_seen.setdefault(x, i)
    typical = pool / 5
    long_wait = sorted((x for x in range(1, pool + 1) if last_seen.get(x, len(H)) >= 3 * typical),
                       key=lambda x: -last_seen.get(x, len(H)))
    out.append(_finding("overdue", f"Numbers unseen for {3 * typical:.0f}+ draws (3x the usual gap)",
                        f"{len(long_wait)}" + (f" ({', '.join(f'{x:02d}' for x in long_wait[:6])})" if long_wait else ""),
                        f"about {pool * (1 - 5 / pool) ** (3 * typical):.1f}",
                        _z_poisson(len(long_wait), pool * (1 - 5 / pool) ** (3 * typical)), lean=long_wait))

    # Gaps between sorted numbers (the "delta" shape).
    ds = [_deltas(c) for c in whites]
    med = [int(statistics.median(col)) for col in zip(*ds)]
    out.append(_finding("deltas", "Typical gaps between sorted numbers",
                        "first " + str(med[0]) + ", then " + " / ".join(str(x) for x in med[1:]),
                        f"about {pool / 6:.0f} each", 0.0, lean=med))

    # Bonus ball.
    bonus = [b for _, b in W]
    bf = Counter(bonus)
    pb = 1 / bonus_pool
    hot_b = sorted(range(1, bonus_pool + 1), key=lambda x: (-bf[x], x))[:3]
    out.append(_finding("bonus_hot", "Most frequent bonus ball",
                        ", ".join(f"{x:02d} ({bf[x]}x)" for x in hot_b), f"about {n * pb:.1f} each",
                        _z_max(bf[hot_b[0]], n, pb, bonus_pool), lean=hot_b))
    brep = sum(H[i][1] == H[i + 1][1] for i in range(min(window, len(H) - 1)))
    m = min(window, len(H) - 1)
    out.append(_finding("bonus_repeat", "Bonus ball repeated from the draw before",
                        f"{brep} of {m}", f"about {m * pb:.1f}", _z_rate(brep, m, pb)))
    bodd = sum(b % 2 for b in bonus)
    po = ((bonus_pool + 1) // 2) / bonus_pool
    out.append(_finding("bonus_odd", "Odd bonus balls", f"{bodd} of {n}", f"{100 * po:.0f}%",
                        _z_rate(bodd, n, po)))
    return out


def find_patterns(H, pool, bonus_pool, windows=WINDOWS):
    """All findings for every window, with a shared multiple-comparison bar."""
    blocks = []
    for window in windows:
        if len(H) >= min(window, 10):
            blocks.append({"window": min(window, len(H)), "findings": window_findings(H, pool, bonus_pool, window)})
    tests = sum(1 for b in blocks for f in b["findings"] if f["key"] != "deltas")
    bar = bar_for(tests)
    for b in blocks:
        for f in b["findings"]:
            f["stands_out"] = abs(f["z"]) >= bar
    return {"bar": bar, "tests": tests, "windows": blocks, "note": PATTERN_NOTE}


# ------------------------------------------------------------------------ profile for picks
def profile(H, pool, bonus_pool):
    """Targets and number scores for the Pattern match line."""
    recent = H[:PROFILE_WINDOW]
    f = {x["key"]: x for x in window_findings(H, pool, bonus_pool, PROFILE_WINDOW)}
    score = Counter()
    for window, weight in ((10, 3.0), (25, 2.0), (50, 1.0), (100, 0.5)):
        for c, _ in H[:window]:
            for x in c:
                score[x] += weight / max(1, min(window, len(H)))
    follow = (f.get("followers") or {}).get("lean") or []
    for rank, x in enumerate(follow):
        score[x] += 0.15 * (5 - rank) / 5
    pair_bonus = {tuple(p): 1.0 for p in (f.get("pairs") or {}).get("lean") or []}
    for c, _ in H[:10]:
        for p2 in itertools.combinations(sorted(c), 2):
            pair_bonus[p2] = pair_bonus.get(p2, 0) + 0.3
    bscore = Counter()
    for window, weight in ((10, 3.0), (25, 2.0), (50, 1.0)):
        for _, b in H[:window]:
            bscore[b] += weight / max(1, min(window, len(H)))
    if H and (f.get("bonus_repeat") or {}).get("z", 0) <= 0:
        bscore[H[0][1]] *= 0.5            # a straight repeat is rarer than any other ball
    return {
        "odd": f["odd"]["lean"], "low": f["low"]["lean"], "sum": f["sum"]["lean"],
        "consecutive": f["consecutive"]["lean"], "repeat": f["repeat"]["lean"] if "repeat" in f else 0,
        "decades": f["decades"]["lean"], "digit": f["digit"]["lean"],
        "last": set(H[0][0]) if H else set(), "scores": {x: score.get(x, 0.0) for x in range(1, pool + 1)},
        "pairs": pair_bonus, "bonus": {x: bscore.get(x, 0.0) for x in range(1, bonus_pool + 1)},
        "pool": pool, "window": len(recent),
    }


def fit(combo, prof):
    """How many of the recent shape patterns a line matches (0-7)."""
    c = sorted(combo)
    lo, hi = prof["sum"]
    return sum((
        _odd(c) == prof["odd"],
        _low(c, prof["pool"]) == prof["low"],
        lo <= sum(c) <= hi,
        _has_consecutive(c) == bool(prof["consecutive"]),
        len(set(c) & prof["last"]) == prof["repeat"],
        len({(x - 1) // 10 for x in c}) == prof["decades"],
        (max(Counter(x % 10 for x in c).values()) >= 2) == bool(prof["digit"]),
    ))


def value(combo, prof):
    """Pattern fit first, then recent-number strength and recurring pairs."""
    c = sorted(combo)
    strength = sum(prof["scores"][x] for x in c)
    pairs = sum(prof["pairs"].get(p2, 0) for p2 in itertools.combinations(c, 2))
    return 10 * fit(c, prof) + 20 * strength + pairs


def pattern_line(H, cfg, width=20):
    """Best line among the 20 strongest recent numbers: the 5-of-20 combo with the highest value."""
    prof = profile(H, cfg["whites"], cfg["bonus"])
    ranked = sorted(prof["scores"], key=lambda x: (-prof["scores"][x], x))
    pool = list(ranked[:width])
    # Make room for one repeat from the last draw when recent draws usually had one.
    if prof["repeat"] and not prof["last"] & set(pool):
        pool[-1] = max(prof["last"], key=lambda x: prof["scores"][x])
    best = max(itertools.combinations(sorted(pool), 5), key=lambda c: (value(c, prof), c))
    bonus = max(prof["bonus"], key=lambda x: (prof["bonus"][x], -x))
    return list(best), bonus, prof


def verdict(f, bar):
    """Plain words for a finding's z."""
    z = f.get("z") or 0
    if f.get("key") == "deltas":
        return "shape only"
    if abs(z) >= bar:
        return "stands out"
    if abs(z) >= 2:
        return "a bit high" if z > 0 else "a bit low"
    return "fits chance"


def describe_profile(prof):
    """What the Pattern match line is aiming for, in short phrases."""
    lo, hi = prof["sum"]
    pool = prof["pool"]
    top = sorted(prof["scores"], key=lambda x: (-prof["scores"][x], x))[:6]
    tb = sorted(prof["bonus"], key=lambda x: (-prof["bonus"][x], x))[:3]
    rep = prof["repeat"]
    return [
        f"{prof['odd']} odd / {5 - prof['odd']} even",
        f"{prof['low']} low (1-{pool // 2}) / {5 - prof['low']} high",
        f"sum {lo}-{hi}",
        "one consecutive pair" if prof["consecutive"] else "no consecutive numbers",
        f"{rep} number{'s' if rep != 1 else ''} from the last draw" if rep else "nothing repeated from the last draw",
        f"{prof['decades']} decades",
        "two numbers sharing a last digit" if prof["digit"] else "no shared last digit",
        "strongest recent numbers " + ", ".join(f"{x:02d}" for x in top),
        "bonus favourites " + ", ".join(f"{x:02d}" for x in tb),
    ]

"""Goldie v4. Prior-only, independently ranked signals and a gated ensemble."""
import datetime as dt
import itertools
import math
import random
from collections import Counter
from functools import lru_cache

import lotto_data as data
import lotto_plan as plan

BANDS = ((0, 10), (10, 25), (25, 50), (50, 100))
MIN_HISTORY = 30
VALIDATION = 60
PRIOR_DRAWS = 40
# Per decision, split .05 across two games, both pools and all candidate signals.
MAX_SIGNALS = 7
THRESHOLD = .05 / (2 * 2 * MAX_SIGNALS)


def _history(game, target, draws):
    cfg = data.GAMES[game]
    start = max(cfg["matrix_start"], target - dt.timedelta(days=365))
    rows = sorted((r for r in draws if start <= r[0] < target), reverse=True)
    if (len(rows) < MIN_HISTORY or rows[0][0] != plan.predecessor(game, target)
            or len({r[0] for r in rows}) != len(rows)):
        raise ValueError("Incomplete or duplicated prior history")
    return rows


def _standard(values):
    mean = sum(values) / len(values)
    sd = math.sqrt(sum((x - mean) ** 2 for x in values) / len(values))
    return [(x - mean) / sd if sd else 0. for x in values]


@lru_cache(maxsize=4096)
def _adjusted(n, hits, pool, size):
    # A specified k-set appears in C(5,k)/C(pool,k) of fair draws.
    choices = math.comb(pool, size)
    p = math.comb(5, size) / choices
    tail = sum(math.comb(n, j) * p**j * (1-p)**(n-j) for j in range(hits, n+1))
    return min(1., tail * choices * 2)  # both pairs and triples


def _groups(sequence, pool, size):
    counts = Counter(group for line in sequence
                     for group in itertools.combinations(sorted(line), size))
    values = [0.] * pool
    for group, hits in counts.items():
        p = _adjusted(len(sequence), hits, pool, size)
        if p < .05:
            for number in group:
                values[number-1] += -math.log10(p)
    return values


def _log_odds(probabilities):
    # Keep the effect of the prior when combining standardized signals.
    return [math.log(p / (1-p)) for p in probabilities]


def _features(sequence, pool, count):
    """Newest first. Disjoint bands, with no forced exclusions for recent balls."""
    p = count / pool
    population = range(1, pool+1)
    counts = Counter(itertools.chain.from_iterable(sequence))
    posterior = [(counts[x] + PRIOR_DRAWS*p)/(len(sequence)+PRIOR_DRAWS) for x in population]
    bands = []
    for start, end in BANDS:
        sample = sequence[start:end]
        n = len(sample)
        if n:
            hits = Counter(itertools.chain.from_iterable(sample))
            bands.append([(hits[x]-n*p)/math.sqrt(n*p*(1-p)) for x in population])
    frequency = [sum(col)/math.sqrt(len(col)) for col in zip(*bands)]
    trend = [a - sum(rest)/len(rest) for a, *rest in zip(*bands)]
    # The outcome following each older draw sharing a ball with the latest draw.
    last = set(sequence[0])
    followers = [sequence[i-1] for i in range(1, len(sequence)) if last.intersection(sequence[i])]
    hits = Counter(itertools.chain.from_iterable(followers))
    transitions = [(hits[x]+PRIOR_DRAWS*p)/(len(followers)+PRIOR_DRAWS) for x in population]
    gaps = [next((j for j, line in enumerate(sequence) if x in line), len(sequence)) for x in population]
    signals = dict(frequency=frequency, bayes=_log_odds(posterior), trend=trend,
                   transition=_log_odds(transitions), gap=gaps)
    if count == 5:
        signals.update(pair=_groups(sequence, pool, 2), triple=_groups(sequence, pool, 3))
    return {name: _standard(vals) for name, vals in signals.items()}


def _top(values, count, seed):
    numbers = list(range(1, len(values)+1))
    random.Random(seed).shuffle(numbers)
    numbers.sort(key=lambda x: -values[x-1])
    return sorted(numbers[:count])


@lru_cache(maxsize=512)
def _null(pool, count, n):
    """Distribution of total matches in n independent draws, without replacement."""
    if not n:
        return (1.,)
    pmf = [math.comb(count, j)*math.comb(pool-count, count-j)/math.comb(pool, count)
           for j in range(count+1)]
    result = [0.] * (count*n+1)
    for i, a in enumerate(_null(pool, count, n-1)):
        for j, b in enumerate(pmf):
            result[i+j] += a*b
    return tuple(result)


def _weights(stats, pool, count):
    strength, tests = {}, {}
    for name, (n, hits) in stats.items():
        tail = min(1., sum(_null(pool, count, n)[hits:]))
        tests[name] = dict(n=n, hits=hits, p=round(tail, 8))
        if n >= MIN_HISTORY and tail < THRESHOLD:
            strength[name] = -math.log10(max(tail, 1e-300))
    return {name: value/sum(strength.values()) for name, value in strength.items()}, tests


def _snapshot(game, rows):
    cfg = data.GAMES[game]
    return {
        "whites": _features([r[1] for r in rows], cfg["whites"], 5),
        "bonus": _features([[r[2]] for r in rows], cfg["bonus"], 1),
    }


def predict(game, target, draws, cache=None):
    """Keep cache local to a single immutable game history during a replay."""
    cache = {} if cache is None else cache
    cfg = data.GAMES[game]
    prior = sorted((r for r in draws if cfg["matrix_start"] <= r[0] < target), reverse=True)
    rows = _history(game, target, prior)
    current = _snapshot(game, rows)
    stats = {scope: {name: [0, 0] for name in vectors} for scope, vectors in current.items()}
    for i, (day, whites, bonus) in enumerate(prior[:VALIDATION]):
        key = (game, day)
        if key not in cache:
            try:
                earlier = _history(game, day, prior[i+1:])
            except ValueError:
                continue
            vectors = _snapshot(game, earlier)
            cache[key] = {}
            for scope, count in (("whites", 5), ("bonus", 1)):
                cache[key][scope] = {
                    name: _top(v, count, f"{game}:{day}:{scope}:{name}")
                    for name, v in vectors[scope].items() if any(v)}
        for scope, winners in (("whites", whites), ("bonus", [bonus])):
            for name, pick in cache[key][scope].items():
                stats[scope][name][0] += 1
                stats[scope][name][1] += len(set(pick).intersection(winners))
    result = dict(version=4, game=game, target_date=str(target), asof=str(rows[0][0]),
                  history=len(rows), weights={}, validation={}, signals={})
    for scope, count in (("whites", 5), ("bonus", 1)):
        weights, tests = _weights(stats[scope], cfg[scope], count)
        vectors = current[scope]
        weights = {name: w for name, w in weights.items() if any(vectors[name])}
        weights = {name: w/sum(weights.values()) for name, w in weights.items()}
        combined = [sum(w*vectors[name][j] for name, w in weights.items()) for j in range(cfg[scope])]
        pick = _top(combined, count, f"goldie-v4:{game}:{target}:{scope}")
        result[scope] = pick if count == 5 else pick[0]
        result["weights"][scope] = weights
        result["validation"][scope] = tests
        result["signals"][scope] = {name: _top(v, count, f"{game}:{target}:{scope}:{name}")
                                    for name, v in vectors.items() if any(v)}
    result["uniform"] = not any(result["weights"].values())
    return result
